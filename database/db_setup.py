import sqlite3
import hashlib
from datetime import datetime, timedelta

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_database():
    """Create all tables and add sample data"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Drop existing tables (fresh start)
    cursor.execute('DROP TABLE IF EXISTS seats')
    cursor.execute('DROP TABLE IF EXISTS bookings')
    cursor.execute('DROP TABLE IF EXISTS schedules')
    cursor.execute('DROP TABLE IF EXISTS buses')
    cursor.execute('DROP TABLE IF EXISTS routes')
    cursor.execute('DROP TABLE IF EXISTS password_reset_tokens')
    cursor.execute('DROP TABLE IF EXISTS users')
    cursor.execute('DROP TABLE IF EXISTS discounts')
    cursor.execute('DROP TABLE IF EXISTS support_tickets')
    cursor.execute('DROP TABLE IF EXISTS cancellation_policies')
    cursor.execute('DROP TABLE IF EXISTS schedule_changes')
    
    # Create users table
    cursor.execute('''
        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'customer',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create password reset tokens table
    cursor.execute('''
        CREATE TABLE password_reset_tokens (
            token_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            used BOOLEAN DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    # Create routes table
    cursor.execute('''
        CREATE TABLE routes (
            route_id INTEGER PRIMARY KEY AUTOINCREMENT,
            origin TEXT NOT NULL,
            destination TEXT NOT NULL,
            distance_km INTEGER,
            base_price REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create buses table
    cursor.execute('''
        CREATE TABLE buses (
            bus_id INTEGER PRIMARY KEY AUTOINCREMENT,
            bus_number TEXT UNIQUE NOT NULL,
            bus_type TEXT NOT NULL,
            total_seats INTEGER NOT NULL,
            status TEXT DEFAULT 'active'
        )
    ''')
    
    # Create schedules table
    cursor.execute('''
        CREATE TABLE schedules (
            schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_id INTEGER NOT NULL,
            bus_id INTEGER NOT NULL,
            departure_date DATE NOT NULL,
            departure_time TIME NOT NULL,
            arrival_time TIME NOT NULL,
            price REAL NOT NULL,
            available_seats INTEGER NOT NULL,
            status TEXT DEFAULT 'scheduled',
            FOREIGN KEY (route_id) REFERENCES routes(route_id),
            FOREIGN KEY (bus_id) REFERENCES buses(bus_id)
        )
    ''')
    
    # Create bookings table
    cursor.execute('''
        CREATE TABLE bookings (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            schedule_id INTEGER NOT NULL,
            booking_ref TEXT UNIQUE NOT NULL,
            num_seats INTEGER NOT NULL,
            total_amount REAL NOT NULL,
            payment_status TEXT DEFAULT 'pending',
            booking_status TEXT DEFAULT 'confirmed',
            booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (schedule_id) REFERENCES schedules(schedule_id)
        )
    ''')
    
    # Create seats table
    cursor.execute('''
        CREATE TABLE seats (
            seat_id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL,
            schedule_id INTEGER NOT NULL,
            seat_number TEXT NOT NULL,
            passenger_name TEXT,
            passenger_age INTEGER,
            FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
            FOREIGN KEY (schedule_id) REFERENCES schedules(schedule_id),
            UNIQUE(schedule_id, seat_number)
        )
    ''')
    
    # Create discounts table
    cursor.execute('''
        CREATE TABLE discounts (
            discount_id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            discount_percent REAL NOT NULL,
            valid_from DATE,
            valid_until DATE,
            max_uses INTEGER,
            current_uses INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Create support_tickets table
    cursor.execute('''
        CREATE TABLE support_tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            category TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            response TEXT,
            responded_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    # Create cancellation_policies table
    cursor.execute('''
        CREATE TABLE cancellation_policies (
            policy_id INTEGER PRIMARY KEY AUTOINCREMENT,
            hours_before_departure INTEGER NOT NULL UNIQUE,
            refund_percent REAL NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create schedule_changes table for tracking modifications
    cursor.execute('''
        CREATE TABLE schedule_changes (
            change_id INTEGER PRIMARY KEY AUTOINCREMENT,
            schedule_id INTEGER NOT NULL,
            change_type TEXT NOT NULL,
            old_value TEXT,
            new_value TEXT,
            changed_by INTEGER,
            change_reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (schedule_id) REFERENCES schedules(schedule_id),
            FOREIGN KEY (changed_by) REFERENCES users(user_id)
        )
    ''')
    
    print("✅ All tables created successfully!")
    
    # Add sample data
    add_sample_data(cursor)
    
    conn.commit()
    conn.close()
    print("✅ Database setup complete!")

def add_sample_data(cursor):
    """Add sample data for testing"""
    
    # Add sample users
    cursor.execute('''
        INSERT INTO users (name, email, phone, password_hash, role)
        VALUES (?, ?, ?, ?, ?)
    ''', ('Admin User', 'admin@bus.com', '1234567890', hash_password('admin123'), 'admin'))
    
    cursor.execute('''
        INSERT INTO users (name, email, phone, password_hash, role)
        VALUES (?, ?, ?, ?, ?)
    ''', ('John Doe', 'john@email.com', '9876543210', hash_password('password123'), 'customer'))
    
    cursor.execute('''
        INSERT INTO users (name, email, phone, password_hash, role)
        VALUES (?, ?, ?, ?, ?)
    ''', ('Jane Smith', 'jane@email.com', '5555555555', hash_password('password123'), 'customer'))
    
    # Add sample routes
    routes = [
        ('Lahore', 'Karachi', 1200, 2000),
        ('Lahore', 'Islamabad', 375, 800),
        ('Karachi', 'Islamabad', 1400, 2500),
        ('Lahore', 'Multan', 350, 600),
        ('Islamabad', 'Peshawar', 170, 500)
    ]
    cursor.executemany('''
        INSERT INTO routes (origin, destination, distance_km, base_price)
        VALUES (?, ?, ?, ?)
    ''', routes)
    
    # Add sample buses
    buses = [
        ('BUS-101', 'AC Sleeper', 40),
        ('BUS-102', 'AC Seater', 45),
        ('BUS-103', 'Non-AC', 50),
        ('BUS-104', 'AC Sleeper', 36),
        ('BUS-105', 'AC Seater', 42)
    ]
    cursor.executemany('''
        INSERT INTO buses (bus_number, bus_type, total_seats)
        VALUES (?, ?, ?)
    ''', buses)
    
    # Add sample schedules (for next 5 days)
    today = datetime.now().date()
    schedules = []
    
    for i in range(5):  # Next 5 days
        date = today + timedelta(days=i)
        schedules.extend([
            (1, 1, date, '08:00', '22:00', 2200, 40),  # Lahore-Karachi
            (1, 4, date, '14:00', '04:00', 2400, 36),  # Lahore-Karachi
            (2, 2, date, '07:00', '12:00', 900, 45),   # Lahore-Islamabad
            (2, 5, date, '15:00', '20:00', 1000, 42),  # Lahore-Islamabad
            (4, 3, date, '09:00', '15:00', 650, 50),   # Lahore-Multan
        ])
    
    cursor.executemany('''
        INSERT INTO schedules (route_id, bus_id, departure_date, departure_time, 
                              arrival_time, price, available_seats)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', schedules)
    
    # Add a sample discount code
    cursor.execute('''
        INSERT INTO discounts (code, discount_percent, valid_from, valid_until, max_uses)
        VALUES (?, ?, ?, ?, ?)
    ''', ('WELCOME10', 10, today, today + timedelta(days=30), 100))
    
    # Add default cancellation policies
    policies = [
        (72, 100, 'Cancel 72+ hours before departure - Full refund'),
        (48, 75, 'Cancel 48-72 hours before departure - 75% refund'),
        (24, 50, 'Cancel 24-48 hours before departure - 50% refund'),
        (6, 25, 'Cancel 6-24 hours before departure - 25% refund'),
        (0, 0, 'Cancel within 6 hours - No refund'),
    ]
    cursor.executemany('''
        INSERT INTO cancellation_policies (hours_before_departure, refund_percent, description)
        VALUES (?, ?, ?)
    ''', policies)
    
    print("✅ Sample data added!")
    print("\n📌 TEST CREDENTIALS:")
    print("   Admin: admin@bus.com / admin123")
    print("   Customer: john@email.com / password123")

def initialize_database():
    """Initialize database - create tables if they don't exist"""
    import os
    
    # Check if database exists
    if not os.path.exists('database.db'):
        print("Database not found. Creating new database...")
        create_database()
    else:
        print("Database already exists. Skipping initialization.")

if __name__ == '__main__':
    create_database()