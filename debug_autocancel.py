"""
Debug auto-cancel logic: create booking, show booking_date and datetime checks
"""
import sqlite3
from database import db_operations as dbops
from datetime import datetime, timedelta

# Create booking
user = dbops.get_user_by_email('john@email.com')
if not user:
    print('No user')
    raise SystemExit
schedules = dbops.get_all_schedules()
if not schedules:
    print('No schedules')
    raise SystemExit
schedule = schedules[0]
res = dbops.create_booking(user.get('user_id'), schedule.get('schedule_id'), ['C1'], [{'name':'Dbg','age':30}], 123.0)
print('create_booking result', res)
booking_id = res.get('booking_id')

# Inspect booking_date
conn = sqlite3.connect('database.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()
cur.execute('SELECT booking_id, booking_date, payment_status, booking_status FROM bookings WHERE booking_id = ?', (booking_id,))
row = cur.fetchone()
print('Before backdate ->', dict(row))

# Evaluate expression used in WHERE
cur.execute("SELECT datetime(booking_date, '+24 hours') AS plus24, datetime('now') AS now, (datetime(booking_date, '+24 hours') < datetime('now')) AS is_older FROM bookings WHERE booking_id = ?", (booking_id,))
row2 = cur.fetchone()
print('Eval before backdate ->', dict(row2))

# Backdate booking_date by 25 hours
past = (datetime.now() - timedelta(hours=25)).strftime('%Y-%m-%d %H:%M:%S')
cur.execute('UPDATE bookings SET booking_date = ? WHERE booking_id = ?', (past, booking_id))
conn.commit()
cur.execute('SELECT booking_id, booking_date FROM bookings WHERE booking_id = ?', (booking_id,))
print('After backdate ->', dict(cur.fetchone()))
cur.execute("SELECT datetime(booking_date, '+24 hours') AS plus24, datetime('now') AS now, (datetime(booking_date, '+24 hours') < datetime('now')) AS is_older FROM bookings WHERE booking_id = ?", (booking_id,))
print('Eval after backdate ->', dict(cur.fetchone()))

conn.close()

print('\nCalling get_pending_bookings_older_than(24):')
print(dbops.get_pending_bookings_older_than(24))

# Clean up
print('\nCleaning up: cancelling booking')
dbops.cancel_booking(booking_id)
print('done')
