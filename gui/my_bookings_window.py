import tkinter as tk
from tkinter import ttk, messagebox
from database import db_operations as dbops

class MyBookingsWindow:
    def __init__(self, master, booking_manager, user=None):
        self.master = master
        self.manager = booking_manager
        self.user = user

        master.title("My Bookings")
        master.geometry("700x500")
        master.configure(bg="#F5F7FA")

        tk.Label(
            master,
            text="My Bookings",
            font=("Arial", 20, "bold"),
            bg="#F5F7FA"
        ).pack(pady=10)

        self.table = ttk.Treeview(
            master,
            columns=("Booking Ref", "Route", "Date", "Time", "Seats", "Total", "Status", "Payment"),
            show="headings",
            height=12
        )

        for col in ("Booking Ref", "Route", "Date", "Time", "Seats", "Total", "Status", "Payment"):
            self.table.heading(col, text=col)
            self.table.column(col, width=85)

        self.table.pack(pady=10, padx=10, fill="both", expand=True)

        # Buttons
        button_frame = tk.Frame(master, bg="#F5F7FA")
        button_frame.pack(pady=10)
        
        tk.Button(
            button_frame,
            text="Cancel Selected Booking",
            bg="#E74C3C",
            fg="white",
            command=self.cancel_booking
        ).pack(side="left", padx=5)
        
        tk.Button(
            button_frame,
            text="View Details",
            bg="#4A90E2",
            fg="white",
            command=self.view_details
        ).pack(side="left", padx=5)
        
        tk.Button(
            button_frame,
            text="Refresh",
            bg="#4CAF50",
            fg="white",
            command=self.load_bookings
        ).pack(side="left", padx=5)

        self.load_bookings()

    def load_bookings(self):
        for row in self.table.get_children():
            self.table.delete(row)

        # Load from database if user is logged in
        if self.user:
            bookings = dbops.get_user_bookings(self.user.get('user_id'))
            for booking in bookings:
                self.table.insert("", "end", iid=str(booking["booking_id"]), values=(
                    booking.get("booking_ref", "N/A"),
                    f"{booking.get('origin', '')} → {booking.get('destination', '')}",
                    booking.get("departure_date", "N/A"),
                    booking.get("departure_time", "N/A"),
                    len(booking.get("seats", [])),
                    f"Rs {booking.get('total_amount', 0)}",
                    booking.get("booking_status", ""),
                    booking.get("payment_status", "")
                ))
        else:
            # Load from in-memory manager
            for booking in self.manager.get_bookings():
                self.table.insert("", "end", iid=str(booking["id"]), values=(
                    booking.get("booking_ref", "N/A"),
                    f"{booking['origin']} → {booking['destination']}",
                    booking["date"],
                    booking["time"],
                    len(booking["seats"]),
                    f"Rs {booking['total']}",
                    "Confirmed",
                    "Pending"
                ))

    def view_details(self):
        """View full booking details"""
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a booking")
            return
        
        booking_id = int(selected[0])
        booking = dbops.get_booking_details(booking_id)
        
        if not booking:
            messagebox.showerror("Error", "Booking not found")
            return
        
        details = f"""
Booking Reference: {booking.get('booking_ref', 'N/A')}
Route: {booking.get('origin')} → {booking.get('destination')}
Date: {booking.get('departure_date')}
Time: {booking.get('departure_time')} - {booking.get('arrival_time')}
Bus: {booking.get('bus_number')} ({booking.get('bus_type')})
Seats: {', '.join([s.get('seat_number') for s in booking.get('seats', [])])}
Total Amount: Rs {booking.get('total_amount')}
Booking Status: {booking.get('booking_status')}
Payment Status: {booking.get('payment_status')}
        """
        messagebox.showinfo("Booking Details", details)

    def cancel_booking(self):
        """Cancel selected booking with confirmation"""
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a booking to cancel")
            return

        booking_id = int(selected[0])
        
        # Get booking details
        booking = dbops.get_booking_details(booking_id)
        if not booking:
            messagebox.showerror("Error", "Booking not found")
            return
        
        # Check if already cancelled
        if booking.get('booking_status') == 'cancelled':
            messagebox.showwarning("Warning", "This booking is already cancelled")
            return
        
        # Confirm cancellation
        confirm = messagebox.askyesno(
            "Confirm Cancellation",
            f"Are you sure you want to cancel booking {booking.get('booking_ref')}?\n\nRefund will be processed based on cancellation policy."
        )
        
        if confirm:
            result = dbops.cancel_booking(booking_id)
            
            if result.get('success'):
                refund_percent = result.get('refund_percent', 0)
                refund_amount = result.get('refund_amount', 0)
                hours_until = result.get('hours_until_departure', 0)
                
                # Determine policy message
                if hours_until >= 72:
                    policy_msg = "100% Full Refund (Cancelled 72+ hours before departure)"
                elif hours_until >= 48:
                    policy_msg = "75% Refund (Cancelled 48-72 hours before departure)"
                elif hours_until >= 24:
                    policy_msg = "50% Refund (Cancelled 24-48 hours before departure)"
                elif hours_until >= 6:
                    policy_msg = "25% Refund (Cancelled 6-24 hours before departure)"
                else:
                    policy_msg = "No Refund (Cancelled within 6 hours of departure)"
                
                messagebox.showinfo(
                    "Success",
                    f"Booking cancelled successfully!\n\n"
                    f"Refund: Rs {refund_amount:.2f} ({refund_percent}%)\n"
                    f"Policy: {policy_msg}\n\n"
                    f"Refund will be processed to your account within 5-7 business days."
                )
                self.load_bookings()
            else:
                messagebox.showerror("Error", result.get('message', 'Failed to cancel booking'))

