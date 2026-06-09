"""
Create a test booking and schedule change, then show what notifications would display on login.
"""
from database import db_operations as dbops
from datetime import datetime, timedelta

# Get a customer user
user = dbops.get_user_by_email('john@email.com')
if not user:
    print("Creating test user...")
    res = dbops.create_user('Test User', 'testuser@test.com', '0000000000', 'pass123')
    user_id = res.get('user_id')
else:
    user_id = user['user_id']
    print(f"Using existing user: {user.get('name')} ({user.get('email')})")

# Get a schedule (or create one if needed)
schedules = dbops.get_all_schedules()
if not schedules:
    print("No schedules found. Creating test schedule...")
    routes = dbops.get_all_routes()
    buses = dbops.get_all_buses()
    if routes and buses:
        tomorrow = (datetime.now() + timedelta(days=1)).date().isoformat()
        sched = dbops.add_schedule(routes[0]['route_id'], buses[0]['bus_id'], tomorrow, '10:00', '15:00', 500.0)
        schedule_id = sched.get('schedule_id')
    else:
        print("ERROR: No routes or buses found")
        exit(1)
else:
    schedule = schedules[0]
    print(f"Using schedule: {schedule.get('origin')} -> {schedule.get('destination')}")
    schedule_id = schedule['schedule_id']

# Create a booking
print(f"\nCreating booking for user ID {user_id}...")
booking = dbops.create_booking(user_id, schedule_id, ['1'], [{'name': 'Test Passenger', 'age': 30}], 500.0)
if booking.get('success'):
    booking_id = booking.get('booking_id')
    booking_ref = booking.get('booking_ref')
    print(f"✓ Booking created: {booking_ref} (ID: {booking_id})")
    
    # Mark as paid
    dbops.update_payment_status(booking_id, 'paid')
    print("✓ Payment marked as paid")
    
    # Now check notifications
    print("\nFetching notifications for user...")
    notifs = dbops.get_user_notifications(user_id)
    print(f"Found {len(notifs)} notification(s):\n")
    
    for i, n in enumerate(notifs, 1):
        print(f"{i}. Type: {n.get('type').upper()}")
        if n.get('type') == 'reminder':
            print(f"   Origin: {n.get('origin')}")
            print(f"   Destination: {n.get('destination')}")
            print(f"   Time: {n.get('departure_time')}")
            print(f"   Booking: {n.get('booking_ref')}")
            print(f"   Bus: {n.get('bus_number')}")
        elif n.get('type') == 'change':
            print(f"   Change: {n.get('change_type')}")
            print(f"   {n.get('old_value')} -> {n.get('new_value')}")
            print(f"   Booking: {n.get('booking_ref')}")
        print()
    
    if notifs:
        print("✓ Notifications will display when user logs in!")
    else:
        print("⚠ No notifications found (schedule may be in the past or not matching criteria)")
else:
    print("ERROR: Failed to create booking")
    print(booking)
