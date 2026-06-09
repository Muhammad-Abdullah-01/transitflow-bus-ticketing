"""
Bus Ticketing System - Main Entry Point
Unified application combining database operations and GUI
"""

import sys
import os
import threading

# Add modules to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'database'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'models'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'gui'))

from gui.login_window import LoginWindow
from database.db_setup import initialize_database
from database import db_operations as dbops
from database.db_operations import auto_cancel_unpaid_bookings
from apscheduler.schedulers.background import BackgroundScheduler
from services.email_service import EmailService
from gui.admin_panel import AdminPanel


def setup_background_tasks():
    """Setup background scheduler for automated tasks"""
    scheduler = BackgroundScheduler()
    
    # Schedule auto-cancel unpaid bookings every hour
    def cancel_unpaid_job():
        """Cancel bookings with pending payment older than 24 hours"""
        try:
            # Cancel unpaid bookings with "pending" status older than 24 hours
            result = auto_cancel_unpaid_bookings(hours=24, status="pending")
            if result.get('success') and result.get('cancelled_count', 0) > 0:
                cancelled_count = result.get('cancelled_count', 0)
                print(f"✅ Auto-cancelled {cancelled_count} unpaid bookings")
                
                # Send notification emails to users
                for booking in result.get('bookings', []):
                    try:
                        EmailService.send_booking_cancelled_email(
                            booking.get('email'),
                            booking.get('name'),
                            booking.get('booking_ref')
                        )
                    except Exception as e:
                        print(f"Error sending email: {e}")
        except Exception as e:
            print(f"Error in auto-cancel job: {e}")
    
    # Schedule departure reminders every hour
    def departure_reminder_job():
        """Send reminders for departures within next 24 hours"""
        try:
            upcoming = dbops.get_upcoming_departures(hours_ahead=24)
            reminder_count = 0
            
            for booking in upcoming:
                try:
                    EmailService.send_departure_reminder(
                        booking.get('email'),
                        booking.get('name'),
                        booking.get('booking_ref'),
                        booking.get('origin'),
                        booking.get('destination'),
                        booking.get('departure_time'),
                        booking.get('bus_number')
                    )
                    reminder_count += 1
                except Exception as e:
                    print(f"Error sending reminder: {e}")
            
            if reminder_count > 0:
                print(f"✅ Sent {reminder_count} departure reminders")
        except Exception as e:
            print(f"Error in departure reminder job: {e}")
    
    # Run every hour
    scheduler.add_job(cancel_unpaid_job, 'interval', hours=1, id='auto_cancel_unpaid')
    scheduler.add_job(departure_reminder_job, 'interval', hours=1, id='departure_reminders')

    # New: per-minute notification job
    def minute_notification_job():
        """Run every minute to:
        - send booking confirmation ~1 minute after booking
        - send departure reminders every minute for departures within next 60 minutes
        """
        try:
            # 1) Booking confirmations approximately 60 seconds after booking creation
            try:
                # look for bookings created between 60 and 70 seconds ago
                recent = dbops.get_bookings_created_between_seconds(60, 70)
                for b in recent:
                    try:
                        EmailService.send_booking_confirmation(
                            b.get('email'),
                            b.get('name'),
                            b.get('booking_ref'),
                            b.get('origin'),
                            b.get('destination'),
                            b.get('departure_date'),
                            b.get('total_amount')
                        )
                    except Exception as e:
                        print(f"Error sending booking confirmation email: {e}")
            except Exception as e:
                print(f"Error checking recent bookings: {e}")

            # 2) Frequent departure reminders for near departures (next 60 minutes)
            try:
                upcoming_min = dbops.get_departures_within_minutes(minutes_ahead=60)
                for booking in upcoming_min:
                    try:
                        EmailService.send_departure_reminder(
                            booking.get('email'),
                            booking.get('name'),
                            booking.get('booking_ref'),
                            booking.get('origin'),
                            booking.get('destination'),
                            booking.get('departure_time'),
                            booking.get('bus_number')
                        )
                    except Exception as e:
                        print(f"Error sending frequent departure reminder: {e}")
            except Exception as e:
                print(f"Error fetching minute-based departures: {e}")

        except Exception as e:
            print(f"Error in minute_notification_job: {e}")

    # Run every minute (use interval trigger)
    scheduler.add_job(minute_notification_job, 'interval', minutes=1, id='minute_notifications')
    
    scheduler.start()
    return scheduler


def admin_panel():
    """Admin panel for managing routes, schedules, and ticket prices."""
    while True:
        print("\nAdmin Panel")
        print("1. Add Route")
        print("2. Update Route")
        print("3. Delete Route")
        print("4. Add Schedule")
        print("5. Update Schedule")
        print("6. Delete Schedule")
        print("7. Add Ticket Price")
        print("8. Update Ticket Price")
        print("9. Delete Ticket Price")
        print("0. Exit Admin Panel")
        
        choice = input("Enter your choice: ")
        
        if choice == "1":
            add_route()
        elif choice == "2":
            update_route()
        elif choice == "3":
            delete_route()
        elif choice == "4":
            add_schedule()
        elif choice == "5":
            update_schedule()
        elif choice == "6":
            delete_schedule()
        elif choice == "7":
            add_ticket_price()
        elif choice == "8":
            update_ticket_price()
        elif choice == "9":
            delete_ticket_price()
        elif choice == "0":
            break
        else:
            print("Invalid choice. Please try again.")

def add_route():
    """Add a new route."""
    # Placeholder for adding a route
    print("Adding a new route...")

def update_route():
    """Update an existing route."""
    # Placeholder for updating a route
    print("Updating a route...")

def delete_route():
    """Delete an existing route."""
    # Placeholder for deleting a route
    print("Deleting a route...")

def add_schedule():
    """Add a new schedule."""
    # Placeholder for adding a schedule
    print("Adding a new schedule...")

def update_schedule():
    """Update an existing schedule."""
    # Placeholder for updating a schedule
    print("Updating a schedule...")

def delete_schedule():
    """Delete an existing schedule."""
    # Placeholder for deleting a schedule
    print("Deleting a schedule...")

def add_ticket_price():
    """Add a new ticket price."""
    # Placeholder for adding a ticket price
    print("Adding a new ticket price...")

def update_ticket_price():
    """Update an existing ticket price."""
    # Placeholder for updating a ticket price
    print("Updating a ticket price...")

def delete_ticket_price():
    """Delete an existing ticket price."""
    # Placeholder for deleting a ticket price
    print("Deleting a ticket price...")


def main():
    """Main application entry point"""
    # Initialize database if not exists
    print("Initializing database...")
    initialize_database()
    
    # Start background scheduler in separate thread
    print("Starting background tasks...")
    scheduler = setup_background_tasks()
    
    # Start the application GUI
    print("Starting Bus Ticketing System...")
    app = LoginWindow()
    
    try:
        app.run()
    finally:
        # Shutdown scheduler when GUI closes
        scheduler.shutdown()
        print("Background tasks stopped")
    
    # Uncomment the following line to open the admin panel for testing
    # admin_app = AdminPanel()
    # admin_app.mainloop()


if __name__ == "__main__":
    main()
