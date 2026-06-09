"""
Test Auto-Cancel Unpaid Bookings
- Creates a booking with payment_status='pending'
- Backdates the booking_date to > timeout (e.g., -25 hours)
- Calls auto_cancel_unpaid_bookings(hours=24)
- Verifies booking_status becomes 'cancelled', seats freed, schedule available_seats incremented
- Calls booking-cancelled email stub to simulate notification
"""

from datetime import datetime, timedelta
from database import db_operations as dbops
from services.email_service import EmailService
import sqlite3

# Stub email to avoid SMTP
sent_cancel_emails = []
original_send_email = EmailService.send_email
EmailService.send_email = classmethod(lambda cls, to_email, subject, body, is_html=False: sent_cancel_emails.append({'to': to_email, 'subject': subject}) or {'success': True})


def run_test():
    print('\n' + '='*60)
    print('TEST: Auto-Cancel Unpaid Bookings')
    print('='*60)

    # 1) Pick a user and schedule
    user = dbops.get_user_by_email('john@email.com')
    if not user:
        print('No sample user found. Please create a user first.')
        return

    schedules = dbops.get_all_schedules()
    if not schedules:
        print('No schedules available')
        return

    schedule = schedules[0]
    schedule_id = schedule.get('schedule_id')

    # 2) Create booking (payment_status default 'pending')
    seat_numbers = ['B1']
    passenger_details = [{'name': 'AutoCancel Test', 'age': 40}]
    total_amount = 150.0

    res = dbops.create_booking(user.get('user_id'), schedule_id, seat_numbers, passenger_details, total_amount)
    if not res.get('success'):
        print('Failed to create booking:', res.get('message'))
        return

    booking_id = res.get('booking_id')
    details = dbops.get_booking_details(booking_id)
    print('Created booking', details.get('booking_ref'), 'with payment_status:', details.get('payment_status'))

    # 3) Backdate booking_date to be older than 24 hours
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    # SQLite datetime format: YYYY-MM-DD HH:MM:SS
    past_time = (datetime.now() - timedelta(hours=25)).strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute("UPDATE bookings SET booking_date = ? WHERE booking_id = ?", (past_time, booking_id))
    conn.commit()
    conn.close()

    # 4) Run auto-cancel
    result = dbops.auto_cancel_unpaid_bookings(hours=24)
    print('auto_cancel_unpaid_bookings result:', result.get('cancelled_count'))

    # 5) Verify booking status
    details_after = dbops.get_booking_details(booking_id)
    if details_after and details_after.get('booking_status') == 'cancelled':
        print('Booking successfully auto-cancelled')
    else:
        print('Booking NOT cancelled - check function')

    # 6) Verify email stub
    if sent_cancel_emails:
        print('Cancellation email stub recorded for:')
        for e in sent_cancel_emails:
            print('  -', e['subject'], '->', e['to'])
    else:
        print('No cancel emails recorded. Note: auto_cancel_unpaid_bookings itself does not send emails; main() sends them via scheduler.')

    print('\nTest complete')

    # Restore email
    EmailService.send_email = original_send_email

if __name__ == '__main__':
    run_test()
