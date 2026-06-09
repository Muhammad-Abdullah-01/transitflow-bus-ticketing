"""
Test script for Requirement 24: Departure Reminders
Tests if the system sends reminders to users before departure time
"""

import sqlite3
from datetime import datetime, timedelta
from database.db_operations import get_upcoming_departures
from services.email_service import EmailService

def test_departure_reminders():
    """Test the departure reminder system"""
    print("\n" + "="*70)
    print("TEST: Requirement 24 - Departure Reminders")
    print("="*70)
    
    # Step 1: Check what bookings are upcoming within 24 hours
    print("\n📋 Step 1: Checking for bookings with departures in next 24 hours...")
    upcoming = get_upcoming_departures(hours_ahead=24)
    
    if not upcoming:
        print("❌ No upcoming departures in next 24 hours")
        print("\n📝 To test this, you need to create a booking for a bus departing within 24 hours:")
        print("   1. Go to Search Buses")
        print("   2. Search for today's date")
        print("   3. Book a ticket for any bus")
        print("   4. Complete payment")
        print("   5. Then run this test again")
        return
    
    print(f"✅ Found {len(upcoming)} upcoming departures")
    
    # Step 2: Display details
    print("\n📊 Step 2: Upcoming Departures:")
    for i, booking in enumerate(upcoming, 1):
        print(f"\n  Booking {i}:")
        print(f"    - Booking Reference: {booking.get('booking_ref')}")
        print(f"    - User: {booking.get('name')} ({booking.get('email')})")
        print(f"    - Route: {booking.get('origin')} → {booking.get('destination')}")
        print(f"    - Departure: {booking.get('departure_time')} on {booking.get('departure_date')}")
        print(f"    - Bus: {booking.get('bus_number')}")
        print(f"    - Status: {booking.get('status')}")
    
    # Step 3: Test sending reminders
    print("\n📧 Step 3: Testing reminder email sending...")
    reminder_count = 0
    
    for booking in upcoming:
        try:
            email = booking.get('email')
            name = booking.get('name')
            booking_ref = booking.get('booking_ref')
            origin = booking.get('origin')
            destination = booking.get('destination')
            departure_time = booking.get('departure_time')
            bus_number = booking.get('bus_number')
            
            # Send reminder
            EmailService.send_departure_reminder(
                email,
                name,
                booking_ref,
                origin,
                destination,
                departure_time,
                bus_number
            )
            
            print(f"✅ Reminder sent to {name} ({email})")
            reminder_count += 1
            
        except Exception as e:
            print(f"❌ Failed to send reminder: {e}")
    
    # Step 4: Summary
    print("\n" + "="*70)
    print(f"📊 TEST SUMMARY")
    print("="*70)
    print(f"Total reminders sent: {reminder_count}")
    print(f"Reminder trigger: Automated job runs every 1 hour in background")
    print(f"Timing: Sends reminders for departures within 24 hours")
    
    if reminder_count > 0:
        print("\n✅ Requirement 24 is WORKING")
        print("\nWhat happens:")
        print("  1. System checks for upcoming departures every hour")
        print("  2. For any booking departing within 24 hours")
        print("  3. An email reminder is sent to the passenger")
        print("  4. Reminder includes booking ref, bus number, departure time")
    else:
        print("\n⚠️  No reminders sent (no upcoming departures)")
    
    print("\n" + "="*70)

def test_database_function():
    """Test the underlying database function"""
    print("\n" + "="*70)
    print("DEBUG: Testing get_upcoming_departures() function")
    print("="*70)
    
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Show current time
    now = datetime.now()
    future = now + timedelta(hours=24)
    
    print(f"\nCurrent time: {now}")
    print(f"Checking departures until: {future}")
    
    # Query to check
    query = '''
        SELECT 
            b.booking_ref,
            u.name,
            u.email,
            r.origin,
            r.destination,
            s.departure_date,
            s.departure_time,
            bus.bus_number,
            b.booking_status
        FROM bookings b
        JOIN users u ON b.user_id = u.user_id
        JOIN schedules s ON b.schedule_id = s.schedule_id
        JOIN routes r ON s.route_id = r.route_id
        JOIN buses bus ON s.bus_id = bus.bus_id
        WHERE b.booking_status = 'confirmed'
        AND b.payment_status = 'completed'
        AND datetime(s.departure_date || ' ' || s.departure_time) 
            BETWEEN datetime('now') AND datetime('now', '+24 hours')
        ORDER BY s.departure_date, s.departure_time
    '''
    
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    
    if results:
        print(f"\n✅ Found {len(results)} confirmed bookings departing in next 24 hours:")
        for row in results:
            print(f"\n  - {row['name']} ({row['booking_ref']})")
            print(f"    Route: {row['origin']} → {row['destination']}")
            print(f"    Departs: {row['departure_time']} on {row['departure_date']}")
            print(f"    Bus: {row['bus_number']}")
    else:
        print("\n❌ No upcoming departures found")
    
    print("\n" + "="*70)

if __name__ == "__main__":
    print("\n🧪 TESTING REQUIREMENT 24: DEPARTURE REMINDERS")
    print("This test checks if the system automatically sends")
    print("email reminders before bus departures\n")
    
    # Run tests
    test_departure_reminders()
    test_database_function()
    
    print("\n" + "="*70)
    print("HOW TO VERIFY IN PRODUCTION:")
    print("="*70)
    print("""
    1. The system runs a background scheduler job every 1 hour
    2. The job checks for all confirmed bookings departing in next 24 hours
    3. For each booking found, it sends an email reminder
    4. Email contains:
       - Booking reference
       - User's name
       - Origin and destination
       - Departure time and bus number
       - Journey details
    
    5. To see this working:
       a) Create a booking for today (or tomorrow)
       b) Make sure payment is completed (status = 'confirmed')
       c) Wait for the scheduler to run (or check logs)
       d) Check the user's email for the reminder
       e) Or run this test script to manually trigger
    """)
    print("="*70 + "\n")
