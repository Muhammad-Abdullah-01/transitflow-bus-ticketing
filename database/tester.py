"""
Comprehensive test script for all database functions
Run this to verify everything works before UI development
"""

from db_operations import *
from datetime import date, timedelta

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def test_user_functions():
    print_section("TESTING USER FUNCTIONS")
    
    # Test registration
    print("\n1. Testing user registration...")
    result = create_user("Test User", "test@test.com", "1111111111", "test123")
    print(f"   Result: {result}")
    
    # Test login
    print("\n2. Testing login...")
    auth = authenticate_user("john@email.com", "password123")
    if auth['success']:
        print(f"   ✅ Login successful - User: {auth['user']['name']}")
        user_id = auth['user']['user_id']
    else:
        print(f"   ❌ Login failed")
        return None
    
    # Test profile update
    print("\n3. Testing profile update...")
    update = update_user_profile(user_id, name="John Updated", phone="9999999999")
    print(f"   Result: {update}")
    
    return user_id

def test_route_and_schedule_functions():
    print_section("TESTING ROUTE & SCHEDULE FUNCTIONS")
    
    # Test get all routes
    print("\n1. Getting all routes...")
    routes = get_all_routes()
    print(f"   ✅ Found {len(routes)} routes")
    if routes:
        print(f"   Sample: {routes[0]['origin']} → {routes[0]['destination']}")
    
    # Test search schedules
    print("\n2. Searching schedules...")
    tomorrow = (date.today() + timedelta(days=1)).strftime('%Y-%m-%d')
    schedules = search_schedules('Lahore', 'Karachi', tomorrow)
    print(f"   ✅ Found {len(schedules)} schedules for tomorrow")
    
    if schedules:
        schedule = schedules[0]
        print(f"   Sample: Bus {schedule['bus_number']} at {schedule['departure_time']}")
        print(f"   Price: {schedule['price']}, Available seats: {schedule['available_seats']}")
        return schedule['schedule_id']
    
    return None

def test_booking_flow(user_id, schedule_id):
    print_section("TESTING BOOKING FLOW")
    
    if not user_id or not schedule_id:
        print("   ❌ Skipping - missing user_id or schedule_id")
        return None
    
    # Get booked seats
    print("\n1. Checking currently booked seats...")
    booked = get_booked_seats(schedule_id)
    print(f"   Currently booked: {booked}")
    
    # Create booking
    print("\n2. Creating new booking...")
    seat_numbers = ['Z1', 'Z2', 'Z3']  # Use unique seats
    passenger_details = [
        {'name': 'Test Passenger 1', 'age': 30},
        {'name': 'Test Passenger 2', 'age': 25},
        {'name': 'Test Passenger 3', 'age': 22}
    ]
    
    booking = create_booking(user_id, schedule_id, seat_numbers, passenger_details, 3000)
    
    if booking['success']:
        booking_id = booking['booking_id']
        print(f"   ✅ Booking successful!")
        print(f"   Booking ID: {booking_id}")
        print(f"   Reference: {booking['booking_ref']}")
    else:
        print(f"   ❌ Booking failed: {booking['message']}")
        return None
    
    # Verify seats booked
    print("\n3. Verifying seats are now booked...")
    booked_after = get_booked_seats(schedule_id)
    print(f"   Booked seats now: {booked_after}")
    
    # Test duplicate booking
    print("\n4. Testing duplicate booking prevention...")
    duplicate = create_booking(user_id, schedule_id, ['Z1'], [{'name': 'Duplicate', 'age': 30}], 1000)
    if not duplicate['success']:
        print(f"   ✅ Correctly prevented: {duplicate['message']}")
    else:
        print(f"   ❌ ERROR: Allowed duplicate booking!")
    
    # Get booking details
    print("\n5. Getting booking details...")
    details = get_booking_details(booking_id)
    if details:
        print(f"   ✅ Details retrieved")
        print(f"   Route: {details['origin']} → {details['destination']}")
        print(f"   Date: {details['departure_date']} at {details['departure_time']}")
        print(f"   Seats: {[s['seat_number'] for s in details['seats']]}")
    
    # Test payment update
    print("\n6. Updating payment status...")
    payment = update_payment_status(booking_id, 'paid')
    print(f"   Result: {payment}")
    
    return booking_id

def test_cancel_booking(booking_id, schedule_id):
    print_section("TESTING BOOKING CANCELLATION")
    
    if not booking_id:
        print("   ❌ Skipping - no booking to cancel")
        return
    
    print("\n1. Checking seats before cancellation...")
    before = get_booked_seats(schedule_id)
    print(f"   Booked seats: {before}")
    
    print("\n2. Cancelling booking...")
    cancel = cancel_booking(booking_id)
    print(f"   Result: {cancel}")
    
    print("\n3. Checking seats after cancellation...")
    after = get_booked_seats(schedule_id)
    print(f"   Booked seats: {after}")
    
    if len(after) < len(before):
        print(f"   ✅ Seats successfully freed up!")
    else:
        print(f"   ❌ Seats not freed!")

def test_discount_codes():
    print_section("TESTING DISCOUNT CODES")
    
    print("\n1. Testing valid discount code...")
    result = validate_discount_code('WELCOME10', 1000)
    print(f"   Original: 1000")
    if result['success']:
        print(f"   ✅ Discount: {result['discount_percent']}%")
        print(f"   Discount amount: {result['discount_amount']}")
        print(f"   Final amount: {result['final_amount']}")
    else:
        print(f"   ❌ Failed: {result['message']}")
    
    print("\n2. Testing invalid discount code...")
    result2 = validate_discount_code('INVALID123', 1000)
    print(f"   Result: {result2['message']}")

def test_admin_reports():
    print_section("TESTING ADMIN REPORTS")
    
    print("\n1. Getting booking statistics...")
    stats = get_booking_stats()
    print(f"   Total bookings: {stats.get('total_bookings', 0)}")
    print(f"   Total revenue: {stats.get('total_revenue', 0)}")
    print(f"   Today's bookings: {stats.get('today_bookings', 0)}")
    print(f"   Pending payments: {stats.get('pending_payments', 0)}")
    
    if stats.get('popular_route'):
        route = stats['popular_route']
        print(f"   Most popular: {route['origin']} → {route['destination']}")
    
    print("\n2. Getting popular routes report...")
    popular = get_popular_routes_report()
    print(f"   ✅ Found {len(popular)} routes")
    for i, route in enumerate(popular[:3], 1):
        print(f"   {i}. {route['origin']} → {route['destination']}: {route['total_bookings']} bookings")

def run_all_tests():
    print("\n" + "="*60)
    print("  🔥 RUNNING COMPREHENSIVE DATABASE TESTS")
    print("="*60)
    
    # Run all test suites
    user_id = test_user_functions()
    schedule_id = test_route_and_schedule_functions()
    booking_id = test_booking_flow(user_id, schedule_id)
    test_cancel_booking(booking_id, schedule_id)
    test_discount_codes()
    test_admin_reports()
    
    print("\n" + "="*60)
    print("  ✅ ALL TESTS COMPLETED!")
    print("="*60)
    print("\n💡 Review the output above to verify all functions work correctly")
    print("💡 If you see any ❌ errors, those need to be fixed\n")

if __name__ == '__main__':
    run_all_tests()