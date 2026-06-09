# Bus Ticketing System - Complete Project Structure

This is a comprehensive, unified bus ticketing system combining database operations, data models, and GUI components into a well-organized, professional application.

## Project Structure

```
bus_ticketing_system/
│
├── main.py                 # Entry point - initializes DB and launches GUI
├── database.db             # SQLite database (auto-created)
│
├── database/               # Database module
│   ├── __init__.py
│   ├── db_setup.py        # Database initialization and schema
│   ├── db_operations.py   # All CRUD operations and queries
│   ├── demo.py
│   ├── tester.py
│   ├── readme.md
│   └── __pycache__/
│
├── models/                 # Data models module
│   ├── __init__.py
│   ├── user.py            # User class (customer/admin)
│   ├── bus.py             # Bus, Route, Schedule classes
│   ├── booking.py         # Booking, Seat, Passenger classes
│   └── __pycache__/
│
├── gui/                    # GUI module
│   ├── __init__.py
│   ├── login_window.py    # Login/Register interface
│   └── __pycache__/
│
└── INTEGRATION_GUIDE.md    # This file
```

## Module Overview

### 1. **Database Module** (`database/`)
Handles all database operations and setup.

**Files:**
- `db_setup.py` - Creates database schema and initializes tables
- `db_operations.py` - All database queries (CRUD, search, filtering)
- `demo.py` - Demo/test data generation
- `tester.py` - Database testing utilities

**Key Functions:**
```python
# User operations
authenticate_user(email, password)
create_user(name, email, phone, password, role='customer')
get_user_by_id(user_id)
update_user_profile(user_id, name=None, phone=None)

# Schedule search
search_schedules(origin, destination, date)
get_all_schedules()

# Booking operations
create_booking(user_id, schedule_id, seat_numbers, passenger_details, total_amount)
get_user_bookings(user_id)
cancel_booking(booking_id)

# Admin operations
get_booking_stats()
get_revenue_report(start_date, end_date)
```

---

### 2. **Models Module** (`models/`)
Contains object-oriented data classes representing domain entities.

**Files:**
- `user.py` - User class (customers and admins)
- `bus.py` - Bus, Route, Schedule classes
- `booking.py` - Booking, Seat, Passenger classes

**Example Classes:**

```python
# User Model
user = User(
    user_id=1, 
    name="John Doe",
    email="john@email.com",
    phone="1234567890",
    password_hash="hashed_password",
    role="customer"
)
user.is_admin()
user.to_dict()

# Booking Model
booking = Booking(
    booking_id=1,
    user_id=1,
    schedule_id=5,
    booking_ref="BUS20241201120000001",
    num_seats=2,
    total_amount=4500,
    payment_status="completed"
)
booking.is_paid()
booking.is_confirmed()

# Schedule Model
schedule = Schedule(
    schedule_id=1,
    route_id=1,
    bus_id=1,
    departure_date=date(2024, 12, 1),
    departure_time=time(8, 0),
    arrival_time=time(22, 0),
    price=2200,
    available_seats=35
)
schedule.is_available(2)  # Check if 2 seats available
```

---

### 3. **GUI Module** (`gui/`)
Contains user interface components.

**Files:**
- `login_window.py` - Login and registration interface

**Features:**
- User login with database verification
- User registration with validation
- Password confirmation
- Input validation
- Error handling with message boxes
- Session management

---

## How to Run

```bash
# From project root directory
python main.py
```

**What happens:**
1. Database is initialized (if doesn't exist)
2. Sample data is loaded
3. GUI login window opens
4. User can login or register

---

## Test Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@bus.com | admin123 |
| Customer 1 | john@email.com | password123 |
| Customer 2 | jane@email.com | password123 |

---

## Architecture

```
User Interface (GUI)
        ↓
   LoginWindow (gui/login_window.py)
        ↓
   DB Operations (database/db_operations.py)
        ↓
   Data Models (models/*.py)
        ↓
   SQLite Database (database.db)
```

---

## Key Features

✅ **User Management**
- User registration and login
- Role-based access (admin/customer)
- Password hashing with SHA-256
- Profile management

✅ **Booking System**
- Search available schedules
- Seat selection
- Multiple passenger handling
- Booking confirmation and cancellation

✅ **Schedule Management**
- Route management
- Bus fleet management
- Schedule creation
- Availability tracking

✅ **Admin Features**
- Booking statistics
- Revenue reports
- Route management
- Bus management
- Discount code management

---

## Dependencies

All built-in Python libraries - **No external dependencies required!**

- `tkinter` - GUI framework
- `sqlite3` - Database
- `hashlib` - Password hashing
- `datetime` - Date/time operations

---

## Next Steps for Enhancement

1. **Dashboard Window** - Display main menu after login
2. **Schedule Search UI** - Browse and search available buses
3. **Booking UI** - Select seats and complete bookings
4. **Payment Gateway** - Integrate payment processing
5. **Admin Panel** - Manage routes, buses, schedules
6. **Email Notifications** - Send booking confirmations
7. **Reporting** - Generate booking and revenue reports
8. **User Profile** - View and edit profile information

---

## File Organization Notes

| Component | Status | Location |
|-----------|--------|----------|
| Database Layer | ✅ Complete | `database/` |
| Data Models | ✅ Complete | `models/` |
| GUI Layer | 🔄 In Progress | `gui/` |
| Entry Point | ✅ Complete | `main.py` |

---

**Last Updated:** December 1, 2025  
**Status:** ✅ Structure Complete - Ready for Feature Development
