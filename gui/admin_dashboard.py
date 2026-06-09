"""
Admin Dashboard - Administrative panel for system management
"""

import tkinter as tk
from tkinter import ttk, messagebox
from database import db_operations as dbops
from services.email_service import EmailService


class AdminDashboard:
    """Admin dashboard for managing routes, schedules, and viewing reports"""
    
    def __init__(self, master, user=None):
        self.master = master
        self.user = user
        self.master.title("Admin Dashboard")
        self.master.geometry("900x650")
        self.master.configure(bg="#F5F7FA")
        
        # Check if user is admin
        if user and user.get('role') != 'admin':
            messagebox.showerror("Access Denied", "You don't have admin privileges")
            self.master.destroy()
            return
        
        # Header
        header = tk.Frame(self.master, bg="#1A3A52", height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Admin Dashboard",
            font=("Arial", 16, "bold"),
            bg="#1A3A52",
            fg="white"
        ).pack(side="left", padx=20, pady=15)
        
        tk.Button(
            header,
            text="Logout",
            bg="#E74C3C",
            fg="white",
            command=self.logout
        ).pack(side="right", padx=20, pady=10)
        
        # Tabs
        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tab 1: Dashboard Stats
        self.create_stats_tab()
        
        # Tab 2: Routes Management
        self.create_routes_tab()
        
        # Tab 2.5: Buses Management
        self.create_buses_tab()
        
        # Tab 3: Schedules Management
        self.create_schedules_tab()
        
        # Tab 4: Bookings View
        self.create_bookings_tab()
        
        # Tab 5: Discount Codes
        self.create_discounts_tab()
        
        # Tab 6: Cancellation Policies
        self.create_policies_tab()
    
    def create_stats_tab(self):
        """Create dashboard statistics tab"""
        stats_frame = tk.Frame(self.notebook, bg="#F5F7FA")
        self.notebook.add(stats_frame, text="Dashboard")
        
        tk.Label(stats_frame, text="Booking Statistics", font=("Arial", 14, "bold"), bg="#F5F7FA").pack(pady=10)
        
        # Get stats
        stats = dbops.get_booking_stats()
        
        # Stats cards
        cards_frame = tk.Frame(stats_frame, bg="#F5F7FA")
        cards_frame.pack(fill="x", padx=20, pady=10)
        
        stats_data = [
            ("Total Bookings", stats.get('total_bookings', 0), "#4CAF50"),
            ("Total Revenue", f"Rs {stats.get('total_revenue', 0)}", "#2196F3"),
            ("Today's Bookings", stats.get('today_bookings', 0), "#FF9800"),
            ("Pending Payments", stats.get('pending_payments', 0), "#F44336"),
        ]
        
        for label, value, color in stats_data:
            card = tk.Frame(cards_frame, bg=color, relief="raised", bd=2)
            card.pack(side="left", fill="both", expand=True, padx=10, pady=10)
            
            tk.Label(card, text=label, font=("Arial", 10), bg=color, fg="white").pack(pady=(10, 0))
            tk.Label(card, text=str(value), font=("Arial", 16, "bold"), bg=color, fg="white").pack(pady=(0, 10))
        
        # Popular route
        popular = stats.get('popular_route')
        if popular:
            tk.Label(
                stats_frame,
                text=f"Most Popular Route: {popular.get('origin')} → {popular.get('destination')} ({popular.get('count')} bookings)",
                font=("Arial", 11),
                bg="#F5F7FA"
            ).pack(pady=10)
        
        # Revenue report
        tk.Label(stats_frame, text="Recent Revenue Report", font=("Arial", 12, "bold"), bg="#F5F7FA").pack(pady=(20, 10))
        
        report = dbops.get_revenue_report()
        
        report_frame = ttk.Treeview(
            stats_frame,
            columns=("Date", "Bookings", "Revenue", "Passengers"),
            show="headings",
            height=10
        )
        
        for col in ("Date", "Bookings", "Revenue", "Passengers"):
            report_frame.heading(col, text=col)
            report_frame.column(col, width=150)
        
        for row in report[:10]:
            report_frame.insert("", "end", values=(
                row.get('date'),
                row.get('total_bookings'),
                f"Rs {row.get('revenue', 0)}",
                row.get('total_seats')
            ))
        
        report_frame.pack(padx=20, pady=10, fill="both", expand=True)
    
    def create_routes_tab(self):
        """Create routes management tab"""
        routes_frame = tk.Frame(self.notebook, bg="#F5F7FA")
        self.notebook.add(routes_frame, text="Routes")
        
        # Form to add new route
        form_frame = tk.LabelFrame(routes_frame, text="Add New Route", bg="#F5F7FA", padx=10, pady=10)
        form_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(form_frame, text="Origin:", bg="#F5F7FA").grid(row=0, column=0, sticky="w")
        origin_entry = tk.Entry(form_frame)
        origin_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Destination:", bg="#F5F7FA").grid(row=1, column=0, sticky="w")
        dest_entry = tk.Entry(form_frame)
        dest_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Distance (km):", bg="#F5F7FA").grid(row=2, column=0, sticky="w")
        distance_entry = tk.Entry(form_frame)
        distance_entry.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Base Price (Rs):", bg="#F5F7FA").grid(row=3, column=0, sticky="w")
        price_entry = tk.Entry(form_frame)
        price_entry.grid(row=3, column=1, padx=5, pady=5)
        
        def add_route():
            try:
                result = dbops.add_route(
                    origin_entry.get(),
                    dest_entry.get(),
                    int(distance_entry.get()),
                    float(price_entry.get())
                )
                if result.get('success'):
                    messagebox.showinfo("Success", "Route added successfully")
                    origin_entry.delete(0, tk.END)
                    dest_entry.delete(0, tk.END)
                    distance_entry.delete(0, tk.END)
                    price_entry.delete(0, tk.END)
                    self.refresh_routes_view(routes_tree)
                else:
                    messagebox.showerror("Error", result.get('message', 'Failed to add route'))
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        tk.Button(form_frame, text="Add Route", bg="#4A90E2", fg="white", command=add_route).grid(row=4, column=1, pady=10)
        
        # Routes list
        tk.Label(routes_frame, text="All Routes", font=("Arial", 12, "bold"), bg="#F5F7FA").pack(pady=(10, 5))
        
        routes_tree = ttk.Treeview(
            routes_frame,
            columns=("Origin", "Destination", "Distance", "Base Price"),
            show="headings",
            height=10
        )
        
        for col in ("Origin", "Destination", "Distance", "Base Price"):
            routes_tree.heading(col, text=col)
            routes_tree.column(col, width=150)
        
        routes_tree.pack(padx=10, pady=10, fill="both", expand=True)

        # Buttons for route actions
        btn_frame = tk.Frame(routes_frame, bg="#F5F7FA")
        btn_frame.pack(fill="x", padx=10, pady=(0, 10))

        tk.Button(btn_frame, text="Refresh", bg="#4CAF50", fg="white", command=lambda: self.refresh_routes_view(routes_tree)).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Edit Selected", bg="#4A90E2", fg="white", command=lambda: self.edit_route(routes_tree)).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete Selected", bg="#E74C3C", fg="white", command=lambda: self.delete_route(routes_tree)).pack(side="left", padx=5)

        self.refresh_routes_view(routes_tree)
    
    def refresh_routes_view(self, tree):
        """Refresh routes tree view"""
        for item in tree.get_children():
            tree.delete(item)
        
        routes = dbops.get_all_routes()
        for route in routes:
            tree.insert("", "end", iid=str(route.get('route_id')), values=(
                route.get('origin'),
                route.get('destination'),
                route.get('distance_km'),
                f"Rs {route.get('base_price')}"
            ))

    def edit_route(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a route to edit")
            return

        route_id = int(selected[0])
        routes = dbops.get_all_routes()
        route = next((r for r in routes if r['route_id'] == route_id), None)
        if not route:
            messagebox.showerror("Error", "Route not found")
            return

        edit_win = tk.Toplevel(self.master)
        edit_win.title("Edit Route")
        edit_win.geometry("400x250")
        edit_win.configure(bg="#F5F7FA")

        form = tk.Frame(edit_win, bg="#F5F7FA")
        form.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(form, text="Origin:", bg="#F5F7FA").grid(row=0, column=0, sticky="w")
        origin_e = tk.Entry(form)
        origin_e.grid(row=0, column=1, padx=5, pady=5)
        origin_e.insert(0, route.get('origin'))

        tk.Label(form, text="Destination:", bg="#F5F7FA").grid(row=1, column=0, sticky="w")
        dest_e = tk.Entry(form)
        dest_e.grid(row=1, column=1, padx=5, pady=5)
        dest_e.insert(0, route.get('destination'))

        tk.Label(form, text="Distance (km):", bg="#F5F7FA").grid(row=2, column=0, sticky="w")
        dist_e = tk.Entry(form)
        dist_e.grid(row=2, column=1, padx=5, pady=5)
        dist_e.insert(0, str(route.get('distance_km')))

        tk.Label(form, text="Base Price (Rs):", bg="#F5F7FA").grid(row=3, column=0, sticky="w")
        price_e = tk.Entry(form)
        price_e.grid(row=3, column=1, padx=5, pady=5)
        price_e.insert(0, str(route.get('base_price')))

        def save():
            try:
                res = dbops.update_route(route_id, origin_e.get(), dest_e.get(), int(dist_e.get()), float(price_e.get()))
                if res.get('success'):
                    messagebox.showinfo("Success", "Route updated")
                    edit_win.destroy()
                    self.refresh_routes_view(tree)
                else:
                    messagebox.showerror("Error", res.get('message', 'Failed to update'))
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(form, text="Save Changes", bg="#4CAF50", fg="white", command=save).grid(row=4, column=1, pady=10)

    def delete_route(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a route to delete")
            return
        route_id = int(selected[0])
        if messagebox.askyesno("Confirm", "Delete selected route? This will remove associated schedules." ):
            res = dbops.delete_route(route_id)
            if res.get('success'):
                messagebox.showinfo("Deleted", "Route deleted")
                self.refresh_routes_view(tree)
                # also refresh schedules if visible
                for tab in self.notebook.tabs():
                    try:
                        child = self.notebook.nametowidget(tab)
                    except Exception:
                        child = None
                # refresh schedules tab by calling refresh_schedules_view if available
                try:
                    self.refresh_schedules_view
                except Exception:
                    pass
            else:
                messagebox.showerror("Error", res.get('message', 'Failed to delete'))
    
    def create_schedules_tab(self):
        """Create schedules management tab"""
        schedules_frame = tk.Frame(self.notebook, bg="#F5F7FA")
        self.notebook.add(schedules_frame, text="Schedules")
        
        tk.Label(schedules_frame, text="Create / Manage Schedules", font=("Arial", 12, "bold"), bg="#F5F7FA").pack(pady=10)

        # Form to add a schedule
        form_frame = tk.LabelFrame(schedules_frame, text="Add New Schedule", bg="#F5F7FA", padx=10, pady=10)
        form_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(form_frame, text="Route:", bg="#F5F7FA").grid(row=0, column=0, sticky="w")
        route_cb = ttk.Combobox(form_frame, state='readonly')
        route_cb.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Bus:", bg="#F5F7FA").grid(row=1, column=0, sticky="w")
        bus_cb = ttk.Combobox(form_frame, state='readonly')
        bus_cb.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Date (YYYY-MM-DD):", bg="#F5F7FA").grid(row=2, column=0, sticky="w")
        date_e = tk.Entry(form_frame)
        date_e.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Time (HH:MM):", bg="#F5F7FA").grid(row=3, column=0, sticky="w")
        time_e = tk.Entry(form_frame)
        time_e.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Arrival Time (HH:MM):", bg="#F5F7FA").grid(row=4, column=0, sticky="w")
        arrival_e = tk.Entry(form_frame)
        arrival_e.grid(row=4, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Price (Rs):", bg="#F5F7FA").grid(row=5, column=0, sticky="w")
        price_e = tk.Entry(form_frame)
        price_e.grid(row=5, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Available Seats:", bg="#F5F7FA").grid(row=6, column=0, sticky="w")
        seats_e = tk.Entry(form_frame)
        seats_e.grid(row=6, column=1, padx=5, pady=5)

        def load_route_bus_options():
            routes = dbops.get_all_routes()
            route_map = [f"{r['route_id']}: {r['origin']} → {r['destination']}" for r in routes]
            route_cb['values'] = route_map
            buses = dbops.get_all_buses()
            bus_map = [f"{b['bus_id']}: {b['bus_number']}" for b in buses]
            bus_cb['values'] = bus_map

        load_route_bus_options()

        def add_schedule_action():
            try:
                if not route_cb.get() or not bus_cb.get():
                    messagebox.showwarning("Warning", "Select route and bus")
                    return
                route_id = int(route_cb.get().split(':', 1)[0])
                bus_id = int(bus_cb.get().split(':', 1)[0])
                res = dbops.add_schedule(route_id, bus_id, date_e.get(), time_e.get(), arrival_e.get(), float(price_e.get()), int(seats_e.get()))
                if res.get('success'):
                    messagebox.showinfo("Success", "Schedule added")
                    date_e.delete(0, tk.END)
                    time_e.delete(0, tk.END)
                    arrival_e.delete(0, tk.END)
                    price_e.delete(0, tk.END)
                    seats_e.delete(0, tk.END)
                    self.refresh_schedules_view(schedules_tree)
                else:
                    messagebox.showerror("Error", res.get('message', 'Failed to add schedule'))
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(form_frame, text="Add Schedule", bg="#4A90E2", fg="white", command=add_schedule_action).grid(row=7, column=1, pady=8)

        tk.Label(schedules_frame, text="All Schedules", font=("Arial", 12, "bold"), bg="#F5F7FA").pack(pady=10)

        schedules_tree = ttk.Treeview(
            schedules_frame,
            columns=("Route", "Bus", "Date", "Time", "Arrival", "Price", "Available Seats"),
            show="headings",
            height=15
        )

        for col in ("Route", "Bus", "Date", "Time", "Arrival", "Price", "Available Seats"):
            schedules_tree.heading(col, text=col)
            schedules_tree.column(col, width=120)

        schedules_tree.pack(padx=10, pady=10, fill="both", expand=True)

        # Buttons for schedule actions
        s_btn_frame = tk.Frame(schedules_frame, bg="#F5F7FA")
        s_btn_frame.pack(fill="x", padx=10, pady=(0, 10))
        tk.Button(s_btn_frame, text="Refresh", bg="#4CAF50", fg="white", command=lambda: self.refresh_schedules_view(schedules_tree)).pack(side="left", padx=5)
        tk.Button(s_btn_frame, text="Edit Selected", bg="#4A90E2", fg="white", command=lambda: self.edit_schedule(schedules_tree)).pack(side="left", padx=5)
        tk.Button(s_btn_frame, text="Delete Selected", bg="#E74C3C", fg="white", command=lambda: self.delete_schedule(schedules_tree)).pack(side="left", padx=5)

        self.refresh_schedules_view(schedules_tree)

    def create_buses_tab(self):
        """Create buses management tab"""
        buses_frame = tk.Frame(self.notebook, bg="#F5F7FA")
        self.notebook.add(buses_frame, text="Buses")

        form_frame = tk.LabelFrame(buses_frame, text="Add New Bus", bg="#F5F7FA", padx=10, pady=10)
        form_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(form_frame, text="Bus Number:", bg="#F5F7FA").grid(row=0, column=0, sticky="w")
        bus_number_e = tk.Entry(form_frame)
        bus_number_e.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Bus Type:", bg="#F5F7FA").grid(row=1, column=0, sticky="w")
        bus_type_e = tk.Entry(form_frame)
        bus_type_e.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Total Seats:", bg="#F5F7FA").grid(row=2, column=0, sticky="w")
        total_seats_e = tk.Entry(form_frame)
        total_seats_e.grid(row=2, column=1, padx=5, pady=5)

        def add_bus_action():
            try:
                res = dbops.add_bus(bus_number_e.get(), bus_type_e.get(), int(total_seats_e.get()))
                if res.get('success'):
                    messagebox.showinfo("Success", "Bus added")
                    bus_number_e.delete(0, tk.END)
                    bus_type_e.delete(0, tk.END)
                    total_seats_e.delete(0, tk.END)
                    self.refresh_buses_view(buses_tree)
                    self.refresh_schedules_view
                else:
                    messagebox.showerror("Error", res.get('message', 'Failed to add bus'))
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(form_frame, text="Add Bus", bg="#4A90E2", fg="white", command=add_bus_action).grid(row=3, column=1, pady=8)

        tk.Label(buses_frame, text="All Buses", font=("Arial", 12, "bold"), bg="#F5F7FA").pack(pady=10)

        buses_tree = ttk.Treeview(
            buses_frame,
            columns=("Bus ID", "Bus Number", "Type", "Total Seats"),
            show="headings",
            height=12
        )

        for col in ("Bus ID", "Bus Number", "Type", "Total Seats"):
            buses_tree.heading(col, text=col)
            buses_tree.column(col, width=150)

        buses_tree.pack(padx=10, pady=10, fill="both", expand=True)

        btn_frame = tk.Frame(buses_frame, bg="#F5F7FA")
        btn_frame.pack(fill="x", padx=10, pady=(0, 10))

        tk.Button(btn_frame, text="Refresh", bg="#4CAF50", fg="white", command=lambda: self.refresh_buses_view(buses_tree)).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Edit Selected", bg="#4A90E2", fg="white", command=lambda: self.edit_bus(buses_tree)).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete Selected", bg="#E74C3C", fg="white", command=lambda: self.delete_bus(buses_tree)).pack(side="left", padx=5)

        self.refresh_buses_view(buses_tree)

    def refresh_buses_view(self, tree):
        """Refresh buses tree view"""
        for item in tree.get_children():
            tree.delete(item)

        buses = dbops.get_all_buses()
        for b in buses:
            tree.insert("", "end", iid=str(b.get('bus_id')), values=(
                b.get('bus_id'),
                b.get('bus_number'),
                b.get('bus_type'),
                b.get('total_seats')
            ))

    def edit_bus(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a bus to edit")
            return

        bus_id = int(selected[0])
        buses = dbops.get_all_buses()
        bus = next((b for b in buses if b['bus_id'] == bus_id), None)
        if not bus:
            messagebox.showerror("Error", "Bus not found")
            return

        edit_win = tk.Toplevel(self.master)
        edit_win.title("Edit Bus")
        edit_win.geometry("400x220")
        edit_win.configure(bg="#F5F7FA")

        form = tk.Frame(edit_win, bg="#F5F7FA")
        form.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(form, text="Bus Number:", bg="#F5F7FA").grid(row=0, column=0, sticky="w")
        num_e = tk.Entry(form)
        num_e.grid(row=0, column=1, padx=5, pady=5)
        num_e.insert(0, bus.get('bus_number'))

        tk.Label(form, text="Bus Type:", bg="#F5F7FA").grid(row=1, column=0, sticky="w")
        type_e = tk.Entry(form)
        type_e.grid(row=1, column=1, padx=5, pady=5)
        type_e.insert(0, bus.get('bus_type'))

        tk.Label(form, text="Total Seats:", bg="#F5F7FA").grid(row=2, column=0, sticky="w")
        seats_e = tk.Entry(form)
        seats_e.grid(row=2, column=1, padx=5, pady=5)
        seats_e.insert(0, str(bus.get('total_seats')))

        def save():
            try:
                res = dbops.update_bus(bus_id, num_e.get(), type_e.get(), int(seats_e.get()))
                if res.get('success'):
                    msg = 'Bus updated successfully'
                    if res.get('overbooked_schedules'):
                        msg += f". Note: schedules overbooked: {res.get('overbooked_schedules')}"
                    messagebox.showinfo("Success", msg)
                    edit_win.destroy()
                    self.refresh_buses_view(tree)
                    # refresh schedules view to reflect available seats changes
                    for tab in self.notebook.tabs():
                        try:
                            child = self.notebook.nametowidget(tab)
                        except Exception:
                            child = None
                    self.refresh_schedules_view
                else:
                    messagebox.showerror("Error", res.get('message', 'Failed to update'))
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(form, text="Save Changes", bg="#4CAF50", fg="white", command=save).grid(row=3, column=1, pady=12)

    def delete_bus(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a bus to delete")
            return
        bus_id = int(selected[0])
        if messagebox.askyesno("Confirm", "Delete selected bus? This will fail if schedules exist."):
            res = dbops.delete_bus(bus_id)
            if res.get('success'):
                messagebox.showinfo("Deleted", "Bus deleted")
                self.refresh_buses_view(tree)
            else:
                messagebox.showerror("Error", res.get('message', 'Failed to delete'))
    
    def refresh_schedules_view(self, tree):
        """Refresh schedules tree view"""
        for item in tree.get_children():
            tree.delete(item)
        
        schedules = dbops.get_all_schedules()
        for schedule in schedules:
            tree.insert("", "end", iid=str(schedule.get('schedule_id')), values=(
                f"{schedule.get('origin')} → {schedule.get('destination')}",
                schedule.get('bus_number'),
                schedule.get('departure_date'),
                schedule.get('departure_time'),
                schedule.get('arrival_time'),
                f"Rs {schedule.get('price')}",
                schedule.get('available_seats')
            ))

    def edit_schedule(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a schedule to edit")
            return
        schedule_id = int(selected[0])
        schedules = dbops.get_all_schedules()
        schedule = next((s for s in schedules if s['schedule_id'] == schedule_id), None)
        if not schedule:
            messagebox.showerror("Error", "Schedule not found")
            return

        edit_win = tk.Toplevel(self.master)
        edit_win.title("Edit Schedule")
        edit_win.geometry("450x320")
        edit_win.configure(bg="#F5F7FA")

        form = tk.Frame(edit_win, bg="#F5F7FA")
        form.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(form, text="Route:", bg="#F5F7FA").grid(row=0, column=0, sticky="w")
        route_cb = ttk.Combobox(form, state='readonly')
        route_cb.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Bus:", bg="#F5F7FA").grid(row=1, column=0, sticky="w")
        bus_cb = ttk.Combobox(form, state='readonly')
        bus_cb.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form, text="Date (YYYY-MM-DD):", bg="#F5F7FA").grid(row=2, column=0, sticky="w")
        date_e = tk.Entry(form)
        date_e.grid(row=2, column=1, padx=5, pady=5)
        date_e.insert(0, schedule.get('departure_date'))

        tk.Label(form, text="Time (HH:MM):", bg="#F5F7FA").grid(row=3, column=0, sticky="w")
        time_e = tk.Entry(form)
        time_e.grid(row=3, column=1, padx=5, pady=5)
        time_e.insert(0, schedule.get('departure_time'))

        tk.Label(form, text="Arrival Time (HH:MM):", bg="#F5F7FA").grid(row=4, column=0, sticky="w")
        arrival_e = tk.Entry(form)
        arrival_e.grid(row=4, column=1, padx=5, pady=5)
        arrival_e.insert(0, schedule.get('arrival_time'))

        tk.Label(form, text="Price (Rs):", bg="#F5F7FA").grid(row=5, column=0, sticky="w")
        price_e = tk.Entry(form)
        price_e.grid(row=5, column=1, padx=5, pady=5)
        price_e.insert(0, str(schedule.get('price')))

        tk.Label(form, text="Available Seats:", bg="#F5F7FA").grid(row=6, column=0, sticky="w")
        seats_e = tk.Entry(form)
        seats_e.grid(row=6, column=1, padx=5, pady=5)
        seats_e.insert(0, str(schedule.get('available_seats')))

        # populate combobox options
        routes = dbops.get_all_routes()
        route_map = [f"{r['route_id']}: {r['origin']} → {r['destination']}" for r in routes]
        route_cb['values'] = route_map
        route_cb.set(f"{schedule.get('route_id')}: {schedule.get('origin')} → {schedule.get('destination')}")

        buses = dbops.get_all_buses()
        bus_map = [f"{b['bus_id']}: {b['bus_number']}" for b in buses]
        bus_cb['values'] = bus_map
        bus_cb.set(f"{schedule.get('bus_id')}: {schedule.get('bus_number')}")

        def save():
            try:
                route_id = int(route_cb.get().split(':', 1)[0])
                bus_id = int(bus_cb.get().split(':', 1)[0])
                res = dbops.update_schedule(schedule_id, route_id, bus_id, date_e.get(), time_e.get(), arrival_e.get(), float(price_e.get()), int(seats_e.get()))
                if res.get('success'):
                    messagebox.showinfo("Success", "Schedule updated")
                    # Notify affected users via email about the schedule changes
                    try:
                        affected = dbops.get_affected_bookings_for_schedule(schedule_id)
                        changes = res.get('changes', [])
                        emails_sent = 0
                        for booking in affected:
                            for change in changes:
                                ctype = change.get('type')
                                # Only notify for meaningful change types
                                if ctype not in ('time', 'date', 'bus', 'status', 'cancelled'):
                                    continue
                                try:
                                    EmailService.send_schedule_change_alert(
                                        booking.get('email'),
                                        booking.get('name'),
                                        booking.get('booking_ref'),
                                        booking.get('origin'),
                                        booking.get('destination'),
                                        ctype,
                                        change.get('old'),
                                        change.get('new')
                                    )
                                    emails_sent += 1
                                except Exception as e:
                                    print(f"Error sending schedule change email: {e}")
                        if emails_sent > 0:
                            messagebox.showinfo("Notifications", f"Schedule updated and {emails_sent} notification emails sent to affected users.")
                    except Exception as e:
                        print(f"Error notifying users: {e}")
                    edit_win.destroy()
                    self.refresh_schedules_view(tree)
                else:
                    messagebox.showerror("Error", res.get('message', 'Failed to update'))
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(form, text="Save Changes", bg="#4CAF50", fg="white", command=save).grid(row=7, column=1, pady=12)

    def delete_schedule(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a schedule to delete")
            return
        schedule_id = int(selected[0])
        if messagebox.askyesno("Confirm", "Delete selected schedule?"):
            res = dbops.delete_schedule(schedule_id)
            if res.get('success'):
                messagebox.showinfo("Deleted", "Schedule deleted")
                self.refresh_schedules_view(tree)
            else:
                messagebox.showerror("Error", res.get('message', 'Failed to delete'))
    
    def create_bookings_tab(self):
        """Create bookings view tab"""
        bookings_frame = tk.Frame(self.notebook, bg="#F5F7FA")
        self.notebook.add(bookings_frame, text="Bookings")
        
        tk.Label(bookings_frame, text="All Bookings", font=("Arial", 12, "bold"), bg="#F5F7FA").pack(pady=10)
        
        bookings_tree = ttk.Treeview(
            bookings_frame,
            columns=("Booking Ref", "User", "Route", "Seats", "Amount", "Status", "Payment"),
            show="headings",
            height=15
        )
        
        for col in ("Booking Ref", "User", "Route", "Seats", "Amount", "Status", "Payment"):
            bookings_tree.heading(col, text=col)
            bookings_tree.column(col, width=120)
        
        bookings_tree.pack(padx=10, pady=10, fill="both", expand=True)
        
        self.refresh_bookings_view(bookings_tree)
    
    def refresh_bookings_view(self, tree):
        """Refresh bookings tree view"""
        for item in tree.get_children():
            tree.delete(item)
        
        bookings = dbops.get_all_bookings()
        for booking in bookings:
            tree.insert("", "end", values=(
                booking.get('booking_ref'),
                booking.get('user_name'),
                f"{booking.get('origin')} → {booking.get('destination')}",
                booking.get('num_seats'),
                f"Rs {booking.get('total_amount')}",
                booking.get('booking_status'),
                booking.get('payment_status')
            ))
    
    def create_discounts_tab(self):
        """Create discount codes management tab"""
        discounts_frame = tk.Frame(self.notebook, bg="#F5F7FA")
        self.notebook.add(discounts_frame, text="Discount Codes")
        
        # Form to add discount
        form_frame = tk.LabelFrame(discounts_frame, text="Add Discount Code", bg="#F5F7FA", padx=10, pady=10)
        form_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(form_frame, text="Code:", bg="#F5F7FA").grid(row=0, column=0, sticky="w")
        code_entry = tk.Entry(form_frame)
        code_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Discount %:", bg="#F5F7FA").grid(row=1, column=0, sticky="w")
        percent_entry = tk.Entry(form_frame)
        percent_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Valid From (YYYY-MM-DD):", bg="#F5F7FA").grid(row=2, column=0, sticky="w")
        from_entry = tk.Entry(form_frame)
        from_entry.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Valid Until (YYYY-MM-DD):", bg="#F5F7FA").grid(row=3, column=0, sticky="w")
        until_entry = tk.Entry(form_frame)
        until_entry.grid(row=3, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Max Uses:", bg="#F5F7FA").grid(row=4, column=0, sticky="w")
        max_entry = tk.Entry(form_frame)
        max_entry.grid(row=4, column=1, padx=5, pady=5)
        
        def add_discount():
            try:
                result = dbops.add_discount(
                    code_entry.get(),
                    float(percent_entry.get()),
                    from_entry.get(),
                    until_entry.get(),
                    int(max_entry.get())
                )
                if result.get('success'):
                    messagebox.showinfo("Success", "Discount code added")
                    code_entry.delete(0, tk.END)
                    percent_entry.delete(0, tk.END)
                    from_entry.delete(0, tk.END)
                    until_entry.delete(0, tk.END)
                    max_entry.delete(0, tk.END)
                    self.refresh_discounts_view(discounts_tree)
                else:
                    messagebox.showerror("Error", result.get('message', 'Failed'))
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        tk.Button(form_frame, text="Add Discount", bg="#4A90E2", fg="white", command=add_discount).grid(row=5, column=1, pady=10)
        
        # Discounts list
        tk.Label(discounts_frame, text="Active Discount Codes", font=("Arial", 12, "bold"), bg="#F5F7FA").pack(pady=(10, 5))
        
        discounts_tree = ttk.Treeview(
            discounts_frame,
            columns=("Code", "Discount %", "Valid From", "Valid Until", "Uses", "Max Uses"),
            show="headings",
            height=10
        )
        
        for col in ("Code", "Discount %", "Valid From", "Valid Until", "Uses", "Max Uses"):
            discounts_tree.heading(col, text=col)
            discounts_tree.column(col, width=130)
        
        discounts_tree.pack(padx=10, pady=10, fill="both", expand=True)
        
        self.refresh_discounts_view(discounts_tree)
    
    def refresh_discounts_view(self, tree):
        """Refresh discounts tree view"""
        for item in tree.get_children():
            tree.delete(item)
        
        discounts = dbops.get_all_discounts()
        for discount in discounts:
            tree.insert("", "end", values=(
                discount.get('code'),
                f"{discount.get('discount_percent')}%",
                discount.get('valid_from'),
                discount.get('valid_until'),
                discount.get('current_uses'),
                discount.get('max_uses')
            ))
    
    def create_policies_tab(self):
        """Create cancellation policies management tab"""
        policies_frame = tk.Frame(self.notebook, bg="#F5F7FA")
        self.notebook.add(policies_frame, text="Cancellation Policies")
        
        tk.Label(policies_frame, text="Cancellation Refund Policies", font=("Arial", 14, "bold"), bg="#F5F7FA").pack(pady=10)
        
        # Policies table
        policies_tree = ttk.Treeview(
            policies_frame,
            columns=("Policy ID", "Hours Before", "Refund %", "Description"),
            show="headings",
            height=10
        )
        
        for col in ("Policy ID", "Hours Before", "Refund %", "Description"):
            policies_tree.heading(col, text=col)
            if col == "Description":
                policies_tree.column(col, width=200)
            else:
                policies_tree.column(col, width=120)
        
        policies_tree.pack(padx=10, pady=10, fill="both", expand=True)
        
        # Buttons
        button_frame = tk.Frame(policies_frame, bg="#F5F7FA")
        button_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(
            button_frame,
            text="Refresh",
            bg="#4CAF50",
            fg="white",
            command=lambda: self.refresh_policies_view(policies_tree)
        ).pack(side="left", padx=5)
        
        tk.Button(
            button_frame,
            text="Edit Selected",
            bg="#4A90E2",
            fg="white",
            command=lambda: self.edit_policy(policies_tree)
        ).pack(side="left", padx=5)
        
        self.refresh_policies_view(policies_tree)
    
    def refresh_policies_view(self, tree):
        """Refresh policies tree view"""
        for item in tree.get_children():
            tree.delete(item)
        
        policies = dbops.get_all_cancellation_policies()
        for policy in policies:
            tree.insert("", "end", values=(
                policy.get('policy_id'),
                f"{policy.get('hours_before_departure')}h",
                f"{policy.get('refund_percent')}%",
                policy.get('description', '')
            ), iid=str(policy.get('policy_id')))
    
    def edit_policy(self, tree):
        """Edit selected policy"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a policy")
            return
        
        policy_id = int(selected[0])
        policies = dbops.get_all_cancellation_policies()
        policy = next((p for p in policies if p['policy_id'] == policy_id), None)
        
        if not policy:
            messagebox.showerror("Error", "Policy not found")
            return
        
        # Create edit window
        edit_window = tk.Toplevel(self.master)
        edit_window.title("Edit Cancellation Policy")
        edit_window.geometry("400x250")
        edit_window.configure(bg="#F5F7FA")
        
        # Form
        form = tk.Frame(edit_window, bg="#F5F7FA")
        form.pack(fill="both", expand=True, padx=20, pady=20)
        
        tk.Label(form, text="Hours Before Departure:", bg="#F5F7FA").pack(anchor="w", pady=(10, 0))
        hours_label = tk.Label(form, text=f"{policy.get('hours_before_departure')} hours", font=("Arial", 10, "bold"), bg="#F5F7FA")
        hours_label.pack(anchor="w", pady=5)
        
        tk.Label(form, text="Refund Percentage:", bg="#F5F7FA").pack(anchor="w", pady=(10, 0))
        refund_var = tk.IntVar(value=policy.get('refund_percent'))
        refund_scale = tk.Scale(form, from_=0, to=100, orient=tk.HORIZONTAL, variable=refund_var, bg="#F5F7FA")
        refund_scale.pack(fill="x", pady=5)
        
        tk.Label(form, text="Description:", bg="#F5F7FA").pack(anchor="w", pady=(10, 0))
        desc_entry = tk.Entry(form, font=("Arial", 10))
        desc_entry.insert(0, policy.get('description', ''))
        desc_entry.pack(fill="x", pady=5)
        
        # Save button
        def save_policy():
            result = dbops.update_cancellation_policy(
                policy_id,
                refund_var.get(),
                desc_entry.get()
            )
            
            if result.get('success'):
                messagebox.showinfo("Success", "Policy updated successfully")
                edit_window.destroy()
                self.refresh_policies_view(tree)
            else:
                messagebox.showerror("Error", result.get('message'))
        
        tk.Button(
            form,
            text="Save Changes",
            bg="#4CAF50",
            fg="white",
            command=save_policy
        ).pack(pady=15)
    
    def logout(self):
        """Logout and close admin dashboard"""
        self.master.destroy()
