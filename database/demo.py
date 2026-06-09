"""
Simple demo showing how to use database functions
Run this to see examples of all operations
"""

from db_operations import *
from datetime import date, timedelta

def demo():
    print("="*60)
    print("  BUS TICKETING SYSTEM - DATABASE DEMO")
    print("="*60)
    
    # ========== USER OPERATIONS ==========
    print("\n📌 DEMO 1: User Registration & Login")
    print("-" * 60)
    
    # Register new user
    print("\n1. Registering a new user...")
    result = create_user(
        name="Demo User",
        email="demo@example.com",
        phone="1234567890",
        password="demo123"
    )
    print(f"   Result: {result}")
    
    # Login
    print("\n2. Logging in...")
    auth = authenticate_user("john@email.com", "password123")
    if auth['success']:
        user = auth['user']
        print(f"   ✅ Logged in as: {user['name']}")
        print(f"   Role: {user['role']}")
        user_id = user['user_id']
    
    # ========== SEARCH BUSES ==========
    print("\n\n📌 DEMO 2: Searching for Buses")
    print("-" * 60)
    
    tomorrow = (date.today() + timedelta(days=1)).strftime('%Y-%m-%d')
    print(f"\n1. Searching buses from Lahore to Karachi on {tomorrow}...")
    
    schedules = search_schedules('Lahore', 'Karachi', tomorrow)
    
    if schedules:
        print(f"   ✅ Found {len(schedules)} available buses:\n")
        for i, schedule in enumerate(schedules[:3], 1):  # Show first 3
            print(f"   {i}. Bus: {schedule['bus_number']} ({schedule['bus_type']})")
            print(f"      Time: {schedule['departure_time']} - {schedule['arrival_time']}")
            print(f"      Price: Rs. {schedule['price']}")
            print(f"      Available Seats: {schedule['available_seats']}/{schedule['total_seats']}")
            print()
    else:
        print("   ❌ No buses found")
        return
    
    # ========== BOOKING ==========
    print("\n📌 DEMO 3: Making a Booking")
    print("-" * 60)
    
    selected_schedule = schedules[0]
    schedule_id = selected_schedule['schedule_id']
    
    print(f"\n1. Selected bus: {selected_schedule['bus_number']}")
    print(f"   Checking available seats...")
    
    booked_seats = get_booked_seats(schedule_id)
    print(f"   Currently booked seats: {booked_seats if booked_seats else 'None'}")
    
    print("\n2. Booking seats A1, A2, A3...")
    
    seat_numbers = ['A1', 'A2', 'A3']
    passenger_details = [
        {'name': 'John Doe', 'age': 30},
        {'name': 'Jane Doe', 'age': 28},
        {'name': 'Jimmy Doe', 'age': 5}
    ]
    total_amount = selected_schedule['price'] * len(seat_numbers)
    
    booking = create_booking(
        user_id=user_id,
        schedule_id=schedule_id,
        seat_numbers=seat_numbers,
        passenger_details=passenger_details,
        total_amount=total_amount
    )
    
    if booking['success']:
        print(f"   ✅ Booking successful!")
        print(f"   Booking Reference: {booking['booking_ref']}")
        print(f"   Booking ID: {booking['booking_id']}")
        booking_id = booking['booking_id']
    else:
        print(f"   ❌ Booking failed: {booking['message']}")
        return
    
    # ========== VIEW BOOKING ==========
    print("\n\n📌 DEMO 4: Viewing Booking Details")
    print("-" * 60)
    
    print(f"\n1. Getting details for booking #{booking_id}...")
    details = get_booking_details(booking_id)
    
    if details:
        print(f"\n   ✅ BOOKING DETAILS:")
        print(f"   Reference: {details['booking_ref']}")
        print(f"   Route: {details['origin']} → {details['destination']}")
        print(f"   Bus: {details['bus_number']} ({details['bus_type']})")
        print(f"   Date: {details['departure_date']} at {details['departure_time']}")
        print(f"   Total Amount: Rs. {details['total_amount']}")
        print(f"   Payment Status: {details['payment_status']}")
        print(f"\n   Passengers:")
        for seat in details['seats']:
            print(f"   - Seat {seat['seat_number']}: {seat['passenger_name']} (Age: {seat['passenger_age']})")
    
    # ========== PAYMENT ==========
    print("\n\n📌 DEMO 5: Processing Payment")
    print("-" * 60)
    
    print("\n1. Updating payment status to 'paid'...")
    payment = update_payment_status(booking_id, 'paid')
    if payment['success']:
        print("   ✅ Payment processed successfully!")
    
    # ========== DISCOUNT CODE ==========
    print("\n\n📌 DEMO 6: Applying Discount Code")
    print("-" * 60)
    
    print("\n1. Checking discount code 'WELCOME10' on Rs. 1000...")
    discount = validate_discount_code('WELCOME10', 1000)
    
    if discount['success']:
        print(f"   ✅ Discount Code Valid!")
        print(f"   Discount: {discount['discount_percent']}%")
        print(f"   Original Amount: Rs. 1000")
        print(f"   Discount Amount: Rs. {discount['discount_amount']}")
        print(f"   Final Amount: Rs. {discount['final_amount']}")
    
    # ========== VIEW USER BOOKINGS ==========
    print("\n\n📌 DEMO 7: Viewing User's Booking History")
    print("-" * 60)
    
    print(f"\n1. Getting all bookings for user...")
    user_bookings = get_user_bookings(user_id)
    
    print(f"   ✅ Found {len(user_bookings)} booking(s):\n")
    for booking in user_bookings[:2]:  # Show first 2
        print(f"   • Booking: {booking['booking_ref']}")
        print(f"     Route: {booking['origin']} → {booking['destination']}")
        print(f"     Date: {booking['departure_date']}")
        print(f"     Seats: {len(booking['seats'])} seats")
        print(f"     Status: {booking['booking_status']}")
        print()
    
    # ========== ADMIN STATS ==========
    print("\n📌 DEMO 8: Admin Dashboard Statistics")
    print("-" * 60)
    
    print("\n1. Getting booking statistics...")
    stats = get_booking_stats()
    
    print(f"   ✅ SYSTEM STATISTICS:")
    print(f"   Total Bookings: {stats.get('total_bookings', 0)}")
    print(f"   Total Revenue: Rs. {stats.get('total_revenue', 0)}")
    print(f"   Today's Bookings: {stats.get('today_bookings', 0)}")
    print(f"   Pending Payments: {stats.get('pending_payments', 0)}")
    
    if stats.get('popular_route'):
        route = stats['popular_route']
        print(f"   Most Popular Route: {route['origin']} → {route['destination']}")
    
    # ========== CANCEL BOOKING ==========
    print("\n\n📌 DEMO 9: Cancelling a Booking")
    print("-" * 60)
    
    print(f"\n1. Cancelling booking #{booking_id}...")
    cancel = cancel_booking(booking_id)
    
    if cancel['success']:
        print(f"   ✅ {cancel['message']}")
        print(f"   Seats have been freed up for other passengers")
    
    print("\n" + "="*60)
    print("  ✅ DEMO COMPLETED!")
    print("="*60)
    print("\n💡 This demo showed all major database operations")
    print("💡 Your teammates can use these functions in their UI code\n")

if __name__ == '__main__':
    demo()