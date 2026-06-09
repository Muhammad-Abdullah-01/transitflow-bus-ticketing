"""Quick test: check if notifications show for different users"""
from database import db_operations as dbops

# Test with different sample users
test_emails = ['john@email.com', 'jane@email.com']

for email in test_emails:
    user = dbops.get_user_by_email(email)
    if user:
        print(f"\n{'='*60}")
        print(f"User: {user.get('name')} ({email})")
        print(f"User ID: {user.get('user_id')}")
        
        # Get notifications
        notifs = dbops.get_user_notifications(user.get('user_id'))
        print(f"Total notifications: {len(notifs)}")
        
        for n in notifs:
            if n.get('type') == 'reminder':
                print(f"  [REMINDER] {n.get('origin')} -> {n.get('destination')} at {n.get('departure_time')}")
                print(f"    Booking: {n.get('booking_ref')}")
                print(f"    Bus: {n.get('bus_number')}")
            elif n.get('type') == 'change':
                print(f"  [CHANGE] {n.get('change_type')}: {n.get('old_value')} -> {n.get('new_value')}")
                print(f"    Booking: {n.get('booking_ref')}")
    else:
        print(f"User {email} not found")
