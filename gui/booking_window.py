import tkinter as tk
from .ticket_window import TicketWindow
from .payment_window import PaymentWindow
from database import db_operations as dbops


class BookingWindow:
    def __init__(self, master, bus, booking_manager, user=None):
        self.master = master
        self.bus = bus
        self.manager = booking_manager
        self.user = user

        self.selected_seats = []
        self.price_per_seat = bus.price
        
        # Get booked seats for this schedule
        schedule_id = getattr(bus, 'schedule_id', None) or getattr(bus, 'id', None)
        self.booked_seats = set(dbops.get_booked_seats(schedule_id)) if schedule_id else set()

        self.master.title("Seat Selection")
        self.frame = tk.Frame(master, bg="#FFFFFF")
        self.frame.pack(fill="both", expand=True)

        tk.Label(
            self.frame,
            text=f"Bus: {bus.origin} → {bus.destination}",
            font=("Arial", 16, "bold"),
            bg="#FFFFFF"
        ).pack(pady=10)

        tk.Label(self.frame, text="Select Seats", font=("Arial", 14), bg="#FFFFFF").pack(pady=5)
        
        # Add legend
        legend_frame = tk.Frame(self.frame, bg="#FFFFFF")
        legend_frame.pack(pady=5)
        tk.Label(legend_frame, text="● Available", bg="#90EE90", fg="black", padx=10).pack(side="left", padx=5)
        tk.Label(legend_frame, text="● Booked", bg="#FFB6C6", fg="black", padx=10).pack(side="left", padx=5)
        tk.Label(legend_frame, text="● Selected", bg="#4CAF50", fg="white", padx=10).pack(side="left", padx=5)

        seats_area = tk.Frame(self.frame, bg="#FFFFFF")
        seats_area.pack(pady=10)

        self.buttons = {}
        rows = 5
        cols = 8

        for r in range(rows):
            for c in range(cols):
                seat_id = f"{chr(65+r)}{c+1}"
                is_booked = seat_id in self.booked_seats
                
                btn = tk.Button(
                    seats_area,
                    text=seat_id,
                    width=4,
                    bg="#FFB6C6" if is_booked else "#90EE90",
                    state="disabled" if is_booked else "normal",
                    command=lambda s=seat_id: self.toggle_seat(s) if s not in self.booked_seats else None
                )
                btn.grid(row=r, column=c, padx=4, pady=4)
                self.buttons[seat_id] = btn

        self.total_label = tk.Label(
            self.frame,
            text="Total: Rs 0",
            font=("Arial", 14, "bold"),
            bg="#FFFFFF"
        )
        self.total_label.pack(pady=15)

        tk.Button(
            self.frame,
            text="Confirm Booking",
            bg="#4A90E2",
            fg="white",
            command=self.confirm_booking
        ).pack(pady=5)

    def toggle_seat(self, seat):
        if seat in self.selected_seats:
            self.selected_seats.remove(seat)
            self.buttons[seat].config(bg="#90EE90")
        else:
            self.selected_seats.append(seat)
            self.buttons[seat].config(bg="#4CAF50")

        total = len(self.selected_seats) * self.price_per_seat
        self.total_label.config(text=f"Total: Rs {total}")

    def get_passenger_details(self):
        """Open a window to collect passenger names and ages"""
        if not self.selected_seats:
            return []
        
        passenger_window = tk.Toplevel(self.master)
        passenger_window.title("Passenger Details")
        passenger_window.geometry("400x300")
        passenger_window.configure(bg="#F5F7FA")
        
        tk.Label(passenger_window, text="Enter Passenger Details", font=("Arial", 14, "bold"), bg="#F5F7FA").pack(pady=10)
        
        canvas = tk.Canvas(passenger_window, bg="#F5F7FA", highlightthickness=0)
        scrollbar = tk.Scrollbar(passenger_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#F5F7FA")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        passenger_fields = {}
        
        for i, seat in enumerate(self.selected_seats):
            tk.Label(scrollable_frame, text=f"Seat {seat}", font=("Arial", 10, "bold"), bg="#F5F7FA").pack(anchor="w", pady=(10, 0))
            
            tk.Label(scrollable_frame, text="Name:", bg="#F5F7FA").pack(anchor="w")
            name_entry = tk.Entry(scrollable_frame, width=40)
            name_entry.pack(pady=(0, 5))
            
            tk.Label(scrollable_frame, text="Age:", bg="#F5F7FA").pack(anchor="w")
            age_entry = tk.Entry(scrollable_frame, width=40)
            age_entry.pack(pady=(0, 10))
            
            passenger_fields[seat] = {'name': name_entry, 'age': age_entry}
        
        passenger_data = {}
        
        def collect_and_close():
            for seat, fields in passenger_fields.items():
                name = fields['name'].get().strip()
                age_str = fields['age'].get().strip()
                try:
                    age = int(age_str) if age_str else None
                except ValueError:
                    age = None
                passenger_data[seat] = {'name': name, 'age': age}
            passenger_window.destroy()
        
        tk.Button(scrollable_frame, text="Continue", bg="#4A90E2", fg="white", command=collect_and_close).pack(pady=20)
        
        passenger_window.wait_window()
        return passenger_data

    def confirm_booking(self):
        if not self.selected_seats:
            return

        # Collect passenger details
        passenger_data = self.get_passenger_details()
        
        # If user closed without confirming, abort
        if not passenger_data:
            return

        # If a logged-in user is present and schedules exist in DB, persist booking
        if self.user and hasattr(self.bus, 'schedule_id'):
            user_id = self.user.get('user_id') if isinstance(self.user, dict) else None
            schedule_id = getattr(self.bus, 'schedule_id', None) or getattr(self.bus, 'id', None)
            total_amount = len(self.selected_seats) * self.price_per_seat

            # Build passenger details from collected data
            passenger_details = []
            for seat in self.selected_seats:
                passenger_details.append({
                    'name': passenger_data.get(seat, {}).get('name', ''),
                    'age': passenger_data.get(seat, {}).get('age', None)
                })

            result = dbops.create_booking(user_id, schedule_id, self.selected_seats, passenger_details, total_amount)

            if result.get('success'):
                booking_id = result.get('booking_id')
                details = dbops.get_booking_details(booking_id)
                seats = []
                for s in details.get('seats', []):
                    if isinstance(s, dict):
                        seats.append(s.get('seat_number'))
                    else:
                        seats.append(s)

                ticket_payload = {
                    'booking_id': booking_id,
                    'booking_ref': details.get('booking_ref'),
                    'num_seats': len(self.selected_seats),
                    'total_amount': total_amount,
                    'origin': details.get('origin'),
                    'destination': details.get('destination'),
                    'date': details.get('departure_date') or details.get('date'),
                    'time': details.get('departure_time') or details.get('time'),
                    'seats': seats,
                    'total': details.get('total_amount') or details.get('total')
                }

                # Open payment window
                payment_window = tk.Toplevel(self.master)
                
                def on_payment_success(payment_result):
                    # Send confirmation email
                    from services.email_service import EmailService
                    user_email = self.user.get('email')
                    user_name = self.user.get('name')
                    EmailService.send_payment_confirmation(
                        user_email,
                        user_name,
                        ticket_payload.get('booking_ref'),
                        total_amount,
                        payment_result.get('payment_id', 'N/A')
                    )
                    
                    # Show ticket
                    ticket_win = tk.Toplevel(self.master)
                    TicketWindow(ticket_win, ticket_payload)
                
                PaymentWindow(payment_window, ticket_payload, on_success=on_payment_success)
                return

        # Fallback: add to in-memory manager
        booking = self.manager.add_booking(self.bus, self.selected_seats)

        new = tk.Toplevel(self.master)
        TicketWindow(new, booking)
