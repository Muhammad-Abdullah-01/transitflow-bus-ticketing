# 🚌 TransitFlow: Python Desktop Bus Ticketing & Reservation System

A modular, full-featured Python desktop application for bus reservation and ticketing. It is built with a SQLite database backend, a Tkinter GUI frontend, and integrates third-party services like Stripe for payment processing and SMTP for email alerts and notifications.

---

## 🛠️ Tech Stack & Tools

- **Frontend (GUI)**: Python `tkinter` (including `ttk` and custom styling elements)
- **Backend/Logic**: Python 3.x
- **Database**: SQLite (managed via standard Python `sqlite3` library with Write-Ahead Logging `WAL` enabled for concurrent read/write support)
- **Payment Processing**: Stripe API (using the `stripe` Python SDK)
- **Background Tasks Scheduler**: `APScheduler` (handles auto-cancellations, departure reminders, and near-real-time booking confirmations)
- **Email/Notification Services**: Python `smtplib` & `email.mime` (configured for secure SMTP transmission over TLS)
- **Security**: SHA-256 password hashing via built-in `hashlib`

---

## ✨ Features

- **👤 User Management & Authentication**:
  - Secure registration & login with role-based access control (`customer` or `admin`).
  - SHA-256 hashed password storage.
  - Password reset request system with SMTP email integration.
  - Profile updates (name, phone, credentials).

- **🚌 Route & Bus Fleet Management (Admin)**:
  - Add, update, or delete bus routes and prices.
  - Bus fleet management with status tracking (`active`, etc.) and bus types (e.g., AC Sleeper, AC Seater, Non-AC).
  - Schedule management (assigning routes, buses, departure/arrival times, capacity and seat pricing).

- **🎫 Ticket Booking & Seat Selection (Customer)**:
  - Advanced search filters (search by origin, destination, date, departure time, and bus class).
  - Case-insensitive searching with typo-tolerance/partial-matching support.
  - Interactive seat selector grid preventing double-booking.
  - Multiple passenger booking support with individual details.
  - Discount codes/coupons engine (percentage-based validation, expiration, and usage limits).

- **💳 Stripe Payment Gateway**:
  - Integration with Stripe's Payment Intents API.
  - Secure checkouts using INR currency.
  - Offline Mock Payment fallback for local demo testing without API credentials.

- **📬 Automated Email & Notifications Service**:
  - **Booking Confirmation**: Dispatched automatically within 1 minute of reservation.
  - **Payment Receipts**: Dispatched instantly upon successful transaction.
  - **Departure Reminders**: Hourly and per-minute cron-like checks notifying users of trips starting within the next 24 hours and 60 minutes respectively.
  - **Auto-Cancellation Notification**: Sent if a booking remains unpaid (status: `pending`) for more than 24 hours.
  - **Schedule Change Alert**: Instant broadcast to booked passengers if route, date, time, or bus assignment is modified.

- **📊 Admin Reporting**:
  - Live booking statistics and passenger logs.
  - Revenue analytics report.
  - Cancellation policy config (tiered refund percentages based on cancellation hour thresholds).

---

## 📁 Project Structure

```
bus_ticketing_project/
│
├── main.py                     # Entry point (initializes DB, starts scheduler, launches GUI)
├── database.db                 # SQLite database file (auto-created on first run)
├── requirements.txt            # Python dependencies list
├── INTEGRATION_GUIDE.md        # Technical guide detailing API usage and structure
│
├── database/                   # Database operations module
│   ├── __init__.py
│   ├── db_setup.py            # Database schema creation and sample seed data loading
│   ├── db_operations.py       # SQL CRUD functions, search queries, and transactional logic
│   ├── demo.py                # Development data generators
│   └── tester.py              # Low-level DB query testing utility
│
├── gui/                        # Tkinter user interface classes
│   ├── __init__.py
│   ├── login_window.py        # Login, registration, and session initialization screen
│   ├── forgot_password_window.py # Forgot password reset flow UI
│   ├── user_dashboard.py      # Customer dashboard (searching schedules, viewing bookings, profiles)
│   ├── admin_dashboard.py     # Admin dashboard (managing buses, routes, schedules, revenues)
│   ├── booking_window.py      # Ticket reservation screen (seat layout grid, passenger details)
│   ├── payment_window.py      # Stripe payment input and validation dialog
│   ├── profile_window.py      # User profile edit window
│   ├── my_bookings_window.py  # User booking history list
│   ├── support_window.py      # Customer support ticket filing UI
│   ├── ticket_window.py       # E-Ticket detail viewer
│   └── admin_panel.py         # CLI-based Admin backup panel
│
├── models/                     # Object-Oriented Domain Entity Models
│   ├── __init__.py
│   ├── user.py                # User entity
│   ├── bus.py                 # Bus, Route, and Schedule entities
│   ├── booking.py             # Booking, Seat, and Passenger entities
│   └── booking_manager.py     # Orchestrator model for complex bookings
│
├── payment/                    # Stripe payment integration module
│   ├── __init__.py
│   └── payment_service.py     # Stripe Payment Intent handlers and card format validators
│
├── services/                   # Notification & background services
│   ├── __init__.py
│   └── email_service.py       # SMTP HTML mailers (receipts, cancellations, reminders)
│
├── scripts/                    # Development scripts
│   └── test_notifications.py  # Utility to trigger raw notification alerts
│
└── tests/ (Root scripts)       # Integration & unit test suite
    ├── test_auto_cancel_unpaid.py
    ├── test_case_insensitive.py
    ├── test_departure_reminder.py
    ├── test_payment_confirmation.py
    ├── test_search_filters.py
    └── test_user_notifications.py
```

---

## 🚀 How to Install and Run Locally

Follow these step-by-step instructions to get the application running on your computer.

### Prerequisites
- Python 3.8 or higher installed on your system.
- An internet connection (for Stripe API connection and SMTP email notifications).

### Step 1: Clone the Repository
```bash
git clone https://github.com/your-username/bus-ticketing-system.git
cd bus-ticketing-system
```

### Step 2: Set up a Virtual Environment
It is highly recommended to run this in a Python virtual environment:
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies
Install Stripe, APScheduler, and other required packages:
```bash
pip install -r requirements.txt
```
*(If `requirements.txt` only contains Stripe, you can manually install the required background scheduler using `pip install apscheduler`)*

### Step 4: Configure Environment Variables
Create a file named `.env` in the root folder of the project. Fill in your own configurations. (See [Environment Variables](#-environment-variables-needed) below).

### Step 5: Start the Application
Run the entry-point script. This will automatically set up the SQLite database file (`database.db`), populate it with sample seed data if it doesn't exist, start the background scheduler, and launch the Tkinter graphical interface.
```bash
python main.py
```

---

## 🔑 Environment Variables Needed

Create a `.env` file in the project's root directory:

```env
# Stripe Payment Configuration
STRIPE_API_KEY=sk_test_your_secret_key_here

# SMTP Email Configuration (Gmail Example)
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_gmail_app_password
```

> [!NOTE]
> If `STRIPE_API_KEY` is not provided or fails to initialize, the application automatically falls back to an offline **Mock Payment Engine**, allowing you to test bookings and scheduling without actual Stripe configurations.
> 
> For `SENDER_PASSWORD`, Google Gmail requires creating an **App Password** (via Google Account Settings > Security > 2-Step Verification > App Passwords) rather than using your main account password.

---

## 🔌 API Endpoints (Integration)

As this is a **locally run desktop client (GUI)**, the application does not expose rest API/HTTP endpoints itself. Instead, it operates directly on the local `database.db` via standard SQL queries. 

However, it integrates with external third-party APIs:

### 1. External Stripe API Integrations
- **Create Payment Intent**:
  - SDK Method: `PaymentService.create_payment_intent(amount, booking_ref, customer_email, description)`
  - Endpoint Called: `POST https://api.stripe.com/v1/payment_intents`
  - Purpose: Generates a secure client secret and transaction intent for booking checkouts.
- **Retrieve Payment Intent**:
  - SDK Method: `PaymentService.retrieve_payment_intent(payment_intent_id)`
  - Endpoint Called: `GET https://api.stripe.com/v1/payment_intents/:id`
  - Purpose: Pulls the payment state (`succeeded`, `processing`, or `failed`) directly from Stripe servers.

### 2. External SMTP Integration
- **Server**: `smtp.gmail.com:587` (TLS encrypted connection)
- **Functions**: Dispatching automated booking receipts, payment alerts, departure reminders, and reset tokens.

---

## 🖼️ Screenshots

*Below are placeholders representing the application GUI components:*

| Login & Registration | Search & Seat Grid | Customer Dashboard |
|---|---|---|
| ![Login UI](https://placehold.co/400x600?text=Login+Window) | ![Seat Selection](https://placehold.co/400x600?text=Seat+Selector+Grid) | ![Dashboard UI](https://placehold.co/400x600?text=Customer+Dashboard) |

---

## ⚠️ Known Limitations & Future Improvements

- **Local-Only SQLite**: Using SQLite limits operations to a single physical machine. Migrating to a cloud-based PostgreSQL database is planned for multi-terminal support.
- **Tkinter Styling Limits**: The UI is designed using native Tkinter elements, which have OS-specific widget differences. Future versions will migrate to a modern web client framework or `CustomTkinter` for fluid dark-mode transitions.
- **SMS Notifications**: Currently, communication is limited to SMTP Emails. Integrating an SMS provider (like Twilio) is a future goal.

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
