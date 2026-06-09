"""
Test Payment Confirmation
- Creates a booking (pending payment)
- Marks payment as completed (calls update_payment_status)
- Invokes EmailService.send_payment_confirmation (stubbed)
- Verifies DB payment_status updated
"""

from datetime import datetime
from database import db_operations as dbops
from services.email_service import EmailService

# Simple in-memory stub to capture emails
sent_emails = []

original_send_email = EmailService.send_email

def stub_send_email(to_email, subject, body, is_html=False):
    sent_emails.append({'to': to_email, 'subject': subject, 'body': body, 'is_html': is_html})
    print(f"[stub] Would send email to: {to_email} | subject: {subject}")
    return {'success': True, 'message': 'stubbed'}

# Patch
EmailService.send_email = classmethod(lambda cls, to_email, subject, body, is_html=False: stub_send_email(to_email, subject, body, is_html))

def run_test():
    print('\n' + '='*60)
    print('TEST: Payment Confirmation')
    print('='*60)

    # 1) Find a user and a schedule
    user = dbops.get_user_by_email('john@email.com')
    if not user:
        print('No sample user found. Please create a user first.')
        return

    schedules = dbops.get_all_schedules()
    if not schedules:
        print('No schedules found. Initialize DB with schedules.')
        return

    schedule = schedules[0]
    schedule_id = schedule.get('schedule_id')

    # 2) Create a booking (pending payment)
    seat_numbers = ['A1']
    passenger_details = [{'name': 'Test Passenger', 'age': 30}]
    total_amount = 100.0

    res = dbops.create_booking(user.get('user_id'), schedule_id, seat_numbers, passenger_details, total_amount)
    if not res.get('success'):
        print('Failed to create booking:', res.get('message'))
        return

    booking_id = res.get('booking_id')
    details = dbops.get_booking_details(booking_id)
    print('Created booking:', details.get('booking_ref'))
    print('Initial payment_status:', details.get('payment_status'))

    # 3) Simulate payment completion (update DB)
    update_res = dbops.update_payment_status(booking_id, 'completed')
    print('update_payment_status result:', update_res)

    # 4) Simulate the app's post-payment actions: trigger payment confirmation email
    EmailService.send_payment_confirmation(
        user.get('email'),
        user.get('name'),
        details.get('booking_ref'),
        total_amount,
        'TESTPAY12345'
    )

    # 5) Verify DB
    details_after = dbops.get_booking_details(booking_id)
    print('Post-payment payment_status:', details_after.get('payment_status'))

    # 6) Verify email stub called
    if sent_emails:
        print('Payment confirmation email stub recorded:')
        for e in sent_emails:
            print('  -', e['subject'], '->', e['to'])
    else:
        print('No email recorded (unexpected)')

    print('\nCleaning up: cancelling test booking...')
    # Clean-up: cancel booking (directly delete seats and mark cancelled)
    dbops.cancel_booking(booking_id)
    print('Cleanup done')

    # Restore original
    EmailService.send_email = original_send_email

if __name__ == '__main__':
    run_test()
