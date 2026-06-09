"""Check schedules and create one for tomorrow"""
from database import db_operations as dbops
from datetime import datetime, timedelta

schedules = dbops.get_all_schedules()[:3]
print('Sample schedules:')
for s in schedules:
    dt_str = f"{s.get('departure_date')} at {s.get('departure_time')}"
    print(f"  {s.get('origin')} -> {s.get('destination')}: {dt_str} (ID: {s.get('schedule_id')})")

print(f'\nToday: {datetime.now().date()}')
print(f'Tomorrow: {(datetime.now() + timedelta(days=1)).date()}')

# Create a schedule for tomorrow
tomorrow = (datetime.now() + timedelta(days=1)).date().isoformat()
routes = dbops.get_all_routes()
buses = dbops.get_all_buses()

if routes and buses:
    print(f"\nCreating schedule for tomorrow ({tomorrow})...")
    res = dbops.add_schedule(routes[0]['route_id'], buses[0]['bus_id'], tomorrow, '10:00', '18:00', 500.0)
    if res.get('success'):
        print(f"✓ Schedule created: ID {res.get('schedule_id')}")
        
        # Now create a booking
        user = dbops.get_user_by_email('john@email.com')
        booking = dbops.create_booking(user['user_id'], res.get('schedule_id'), ['2'], [{'name': 'John Passenger', 'age': 30}], 500.0)
        if booking.get('success'):
            booking_id = booking.get('booking_id')
            dbops.update_payment_status(booking_id, 'paid')
            print(f"✓ Booking created and paid: {booking.get('booking_ref')}")
            
            # Check notifications
            notifs = dbops.get_user_notifications(user['user_id'])
            print(f"✓ Notifications found: {len(notifs)}")
            for n in notifs:
                print(f"  - {n.get('type')}: {n.get('origin')} -> {n.get('destination')}")
