import tkinter as tk
from tkinter import ttk
from .booking_window import BookingWindow
from .my_bookings_window import MyBookingsWindow
from models.booking_manager import BookingManager
from database import db_operations as dbops


class Bus:
    def __init__(self, schedule_id, origin, destination, time, price, date, bus_type=""):
        self.id = schedule_id  # schedule_id from DB
        self.schedule_id = schedule_id
        self.origin = origin
        self.destination = destination
        self.time = time
        self.price = price
        self.date = date
        self.bus_type = bus_type


class BusService:
    def __init__(self):
        pass

    def search_buses(self, origin, destination, date):
        # Use db_operations.search_schedules to fetch real schedules
        from datetime import datetime
        
        origin = origin.strip() if origin else ''
        destination = destination.strip() if destination else ''
        date = date.strip() if date else ''

        # If no date provided, use today's date
        if not date:
            date = datetime.now().strftime('%Y-%m-%d')

        schedules = dbops.search_schedules(origin, destination, date)

        results = []
        for s in schedules:
            # map fields from schedule row
            bus = Bus(
                s.get('schedule_id'),
                s.get('origin'),
                s.get('destination'),
                s.get('departure_time'),
                s.get('price'),
                s.get('departure_date')
            )
            results.append(bus)

        return results

    def get_bus_by_id(self, bus_id):
        # Fetch schedule by id
        schedules = dbops.get_all_schedules()
        for s in schedules:
            if s.get('schedule_id') == int(bus_id):
                bus = Bus(
                    s.get('schedule_id'),
                    s.get('origin'),
                    s.get('destination'),
                    s.get('departure_time'),
                    s.get('price'),
                    s.get('departure_date'),
                    s.get('bus_type', '')
                )
                return bus
        return None


class UserDashboard:
    def __init__(self, master, user=None):
        self.master = master
        self.user = user
        self.master.title("User Dashboard")
        self.master.geometry("650x550")

        self.bus_service = BusService()
        self.booking_manager = BookingManager()

        self.frame = tk.Frame(master, bg="#F5F7FA")
        self.frame.pack(fill="both", expand=True)
        
        # User header with logout
        header = tk.Frame(self.frame, bg="#2D82B7", height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        user_name = self.user.get('name', 'User') if self.user else 'User'
        tk.Label(
            header,
            text=f"Welcome, {user_name}",
            font=("Arial", 14, "bold"),
            bg="#2D82B7",
            fg="white"
        ).pack(side="left", padx=20, pady=15)
        
        # Notification bell (shows number of new notifications)
        self.notif_btn = tk.Button(
            header,
            text="🔔 0",
            bg="#FFD966",
            fg="#000",
            command=self.open_notifications_window
        )
        self.notif_btn.pack(side="right", padx=5, pady=10)

        tk.Button(
            header,
            text="My Profile",
            bg="#4A90E2",
            fg="white",
            command=self.open_profile
        ).pack(side="right", padx=5, pady=10)
        
        tk.Button(
            header,
            text="Logout",
            bg="#E74C3C",
            fg="white",
            command=self.logout
        ).pack(side="right", padx=20, pady=10)

        # Track shown notifications during this session to avoid repeat popups
        self._shown_notification_keys = set()
        # Start polling for notifications every 60 seconds
        try:
            self.master.after(2000, lambda: self.poll_notifications())
        except Exception:
            pass

        tk.Label(
            self.frame,
            text="Search Buses",
            font=("Arial", 16, "bold"),
            bg="#F5F7FA"
        ).pack(pady=12)

        form = tk.Frame(self.frame, bg="#F5F7FA")
        form.pack(pady=6)

        tk.Label(form, text="Origin:", bg="#F5F7FA").grid(row=0, column=0, padx=5, sticky="w")
        self.origin_entry = tk.Entry(form, width=15)
        self.origin_entry.grid(row=0, column=1, padx=5)
        self.origin_entry.bind('<KeyRelease>', lambda e: self.update_dropdowns())

        tk.Label(form, text="Destination:", bg="#F5F7FA").grid(row=0, column=2, padx=5, sticky="w")
        self.destination_entry = tk.Entry(form, width=15)
        self.destination_entry.grid(row=0, column=3, padx=5)
        self.destination_entry.bind('<KeyRelease>', lambda e: self.update_dropdowns())

        tk.Label(form, text="Date (YYYY-MM-DD):", bg="#F5F7FA").grid(row=1, column=0, padx=5, sticky="w")
        self.date_entry = tk.Entry(form, width=15)
        self.date_entry.grid(row=1, column=1, padx=5)
        self.date_entry.bind('<KeyRelease>', lambda e: self.update_dropdowns())
        
        tk.Label(form, text="Departure Time:", bg="#F5F7FA").grid(row=1, column=2, padx=5, sticky="w")
        self.time_var = tk.StringVar(value="Any")
        self.time_combo = ttk.Combobox(form, textvariable=self.time_var, width=12, state="readonly")
        self.time_combo.grid(row=1, column=3, padx=5)
        
        tk.Label(form, text="Bus Class:", bg="#F5F7FA").grid(row=2, column=0, padx=5, sticky="w")
        self.class_var = tk.StringVar(value="Any")
        self.class_combo = ttk.Combobox(form, textvariable=self.class_var, width=12, state="readonly")
        self.class_combo['values'] = ("Any", "AC Sleeper", "AC Seater", "Non-AC")
        self.class_combo.grid(row=2, column=1, padx=5)

        tk.Button(
            self.frame,
            text="Search Buses",
            bg="#4A90E2",
            fg="white",
            command=self.search_buses
        ).pack(pady=8)

        # table
        self.table = ttk.Treeview(
            self.frame,
            height=8,
            columns=("Origin", "Destination", "Time", "Class", "Price", "Date"),
            show="headings"
        )
        for col in ("Origin", "Destination", "Time", "Class", "Price", "Date"):
            self.table.heading(col, text=col)
            if col in ("Time", "Class", "Price"):
                self.table.column(col, width=85)
            else:
                self.table.column(col, width=100)
        self.table.pack(pady=10)

        tk.Button(
            self.frame,
            text="Book Selected Bus",
            bg="#4CAF50",
            fg="white",
            command=self.open_booking_window
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="My Bookings",
            bg="#6CAEDD",
            fg="white",
            command=self.open_bookings_window
        ).pack(pady=5)
        
        tk.Button(
            self.frame,
            text="Contact Support",
            bg="#F39C12",
            fg="white",
            command=self.open_support_window
        ).pack(pady=5)

    def update_dropdowns(self):
        """Update departure time and bus class dropdowns based on search criteria"""
        origin = self.origin_entry.get().strip()
        destination = self.destination_entry.get().strip()
        date = self.date_entry.get().strip()
        
        try:
            # Update departure times dropdown
            times = dbops.get_available_departure_times(origin, destination, date)
            current_time = self.time_var.get()
            self.time_combo['values'] = ["Any"] + times
            
            # Keep current selection if still valid, otherwise set to "Any"
            if current_time in ["Any"] + times:
                self.time_combo.set(current_time)
            else:
                self.time_combo.set("Any")
            
            # Update bus types dropdown
            types = dbops.get_available_bus_types(origin, destination, date)
            current_type = self.class_var.get()
            self.class_combo['values'] = ["Any"] + types
            
            # Keep current selection if still valid, otherwise set to "Any"
            if current_type in ["Any"] + types:
                self.class_combo.set(current_type)
            else:
                self.class_combo.set("Any")
        except Exception as e:
            # Silently handle errors when dropdowns can't be updated
            pass

    def search_buses(self):
        origin = self.origin_entry.get().strip()
        destination = self.destination_entry.get().strip()
        date = self.date_entry.get().strip()
        departure_time = self.time_var.get() if self.time_var.get() != "Any" else None
        bus_type = self.class_var.get() if self.class_var.get() != "Any" else None

        # Now all fields are optional - at least one should be provided
        # But we allow empty searches to show all buses

        # Update dropdowns based on current search criteria
        try:
            times = dbops.get_available_departure_times(origin, destination, date)
            self.time_combo['values'] = ["Any"] + times
            if self.time_var.get() not in ["Any"] + times:
                self.time_combo.set("Any")
            
            types = dbops.get_available_bus_types(origin, destination, date)
            self.class_combo['values'] = ["Any"] + types
            if self.class_var.get() not in ["Any"] + types:
                self.class_combo.set("Any")
        except:
            pass

        # Search with all filters (all optional now)
        buses = []
        schedules = dbops.search_schedules(origin, destination, date, departure_time, bus_type)
        
        for s in schedules:
            bus = Bus(
                s.get('schedule_id'),
                s.get('origin'),
                s.get('destination'),
                s.get('departure_time'),
                s.get('price'),
                s.get('departure_date')
            )
            bus.bus_type = s.get('bus_type')
            buses.append(bus)

        for row in self.table.get_children():
            self.table.delete(row)

        for bus in buses:
            self.table.insert("", "end", values=(
                bus.origin, bus.destination, bus.time, bus.bus_type, bus.price, bus.date
            ), iid=str(bus.id))

    def open_booking_window(self):
        selected = self.table.selection()
        if not selected:
            return

        bus_id = int(selected[0])
        bus = self.bus_service.get_bus_by_id(bus_id)
        if not bus:
            return

        new_window = tk.Toplevel(self.master)
        BookingWindow(new_window, bus, self.booking_manager, user=self.user)

    def open_bookings_window(self):
        new = tk.Toplevel(self.master)
        MyBookingsWindow(new, self.booking_manager, self.user)
    
    def open_profile(self):
        """Open user profile window"""
        from .profile_window import ProfileWindow
        profile_window = tk.Toplevel(self.master)
        ProfileWindow(profile_window, self.user)
    
    def open_support_window(self):
        """Open customer support window"""
        from .support_window import SupportWindow
        support_window = tk.Toplevel(self.master)
        SupportWindow(support_window, self.user)
    
    def logout(self):
        """Logout user and return to login window"""
        self.master.destroy()  # Close dashboard
        # Main window (login) will reappear

    def poll_notifications(self, interval_seconds=60):
        """Poll the database for new notifications and update the bell badge."""
        try:
            if not self.user:
                return
            user_id = self.user.get('user_id')
            notifs = dbops.get_user_notifications(user_id)

            new_keys = []
            for n in notifs:
                if n.get('type') == 'reminder':
                    key = f"reminder:{n.get('booking_id')}"
                else:
                    key = f"change:{n.get('change_id')}"

                if key not in self._shown_notification_keys:
                    new_keys.append(key)

            # Update badge
            badge_count = len(notifs)
            self.notif_btn.config(text=f"🔔 {badge_count}")

            # If there are new notifications since last check, show the window once
            if new_keys:
                # mark them shown to avoid repeated popups
                for k in new_keys:
                    self._shown_notification_keys.add(k)
                try:
                    self.open_notifications_window(notifs, only_new=True)
                except Exception:
                    pass

        except Exception:
            pass
        finally:
            try:
                self.master.after(interval_seconds * 1000, lambda: self.poll_notifications(interval_seconds))
            except Exception:
                pass

    def open_notifications_window(self, notifications=None, only_new=False):
        """Open a modal window listing notifications for the user.

        If `notifications` is None, fetches from the database.
        If `only_new` is True, filters to notifications not previously shown.
        """
        try:
            if notifications is None:
                notifications = dbops.get_user_notifications(self.user.get('user_id'))

            # Filter to only-new if requested
            if only_new:
                filtered = []
                for n in notifications:
                    key = f"reminder:{n.get('booking_id')}" if n.get('type') == 'reminder' else f"change:{n.get('change_id')}"
                    if key not in self._shown_notification_keys:
                        filtered.append(n)
                notifications = filtered

            win = tk.Toplevel(self.master)
            win.title("Notifications")
            win.geometry("600x400")
            win.transient(self.master)
            win.grab_set()

            tk.Label(win, text="Notifications", font=("Arial", 14, "bold")).pack(pady=10)

            tree = ttk.Treeview(win, columns=("Type", "Message", "When"), show="headings")
            tree.heading("Type", text="Type")
            tree.heading("Message", text="Message")
            tree.heading("When", text="When")
            tree.column("Type", width=100)
            tree.column("Message", width=360)
            tree.column("When", width=120)
            tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            for n in notifications:
                if n.get('type') == 'reminder':
                    msg = f"Reminder: {n.get('origin')} → {n.get('destination')} at {n.get('departure_time')} (Booking: {n.get('booking_ref')})"
                    when = n.get('created_at')
                    key = f"reminder:{n.get('booking_id')}"
                    tree.insert('', 'end', values=("Reminder", msg, when))
                elif n.get('type') == 'change':
                    ct = n.get('change_type')
                    msg = f"Schedule change ({ct}): {n.get('old_value')} → {n.get('new_value')} (Booking: {n.get('booking_ref')})"
                    when = n.get('created_at')
                    key = f"change:{n.get('change_id')}"
                    tree.insert('', 'end', values=("Change", msg, when))
                else:
                    key = None

                # Mark shown
                if key:
                    self._shown_notification_keys.add(key)

            btn_frame = tk.Frame(win)
            btn_frame.pack(fill=tk.X, pady=8)

            def dismiss():
                win.grab_release()
                win.destroy()

            tk.Button(btn_frame, text="Dismiss", command=dismiss, bg="#2D82B7", fg="white").pack(side=tk.RIGHT, padx=10)
        except Exception:
            return
