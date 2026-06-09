"""
Payment Window - Handles payment UI
"""

import tkinter as tk
from tkinter import messagebox
from payment.payment_service import PaymentService


class PaymentWindow:
    """Window for payment collection"""
    
    def __init__(self, master, booking, on_success=None):
        """
        Initialize payment window
        
        Args:
            master: Parent window
            booking: Booking dict with booking_id, booking_ref, total, etc.
            on_success: Callback function when payment succeeds
        """
        self.master = master
        self.booking = booking
        self.on_success = on_success
        self.payment_service = PaymentService()
        
        self.master.title("Payment")
        self.master.geometry("500x600")
        self.master.configure(bg="#F5F7FA")
        
        # Header
        tk.Label(
            self.master,
            text="Complete Payment",
            font=("Arial", 18, "bold"),
            bg="#F5F7FA"
        ).pack(pady=20)
        
        # Booking summary
        summary_frame = tk.Frame(self.master, bg="#FFFFFF", relief="sunken", bd=1)
        summary_frame.pack(padx=20, pady=10, fill="x")
        
        tk.Label(summary_frame, text=f"Booking Ref: {booking.get('booking_ref', 'N/A')}", bg="#FFFFFF").pack(anchor="w", padx=10, pady=5)
        tk.Label(summary_frame, text=f"Seats: {booking.get('num_seats', 0)}", bg="#FFFFFF").pack(anchor="w", padx=10, pady=5)
        tk.Label(summary_frame, text=f"Total Amount: Rs {booking.get('total_amount', 0)}", font=("Arial", 12, "bold"), fg="#E74C3C", bg="#FFFFFF").pack(anchor="w", padx=10, pady=5)
        
        # Payment method selection
        tk.Label(self.master, text="Payment Method", font=("Arial", 12, "bold"), bg="#F5F7FA").pack(pady=(20, 10))
        
        self.payment_method = tk.StringVar(value="card")
        
        methods = [("Credit/Debit Card", "card"), ("Wallet", "wallet"), ("Bank Transfer", "bank")]
        for method, value in methods:
            tk.Radiobutton(self.master, text=method, variable=self.payment_method, value=value, bg="#F5F7FA").pack(anchor="w", padx=40)
        
        # Card details frame
        self.card_frame = tk.Frame(self.master, bg="#F5F7FA")
        self.card_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Label(self.card_frame, text="Card Number", bg="#F5F7FA").pack(anchor="w")
        self.card_number = tk.Entry(self.card_frame, width=40)
        self.card_number.pack(pady=(0, 10))
        
        tk.Label(self.card_frame, text="Expiry (MM/YY)", bg="#F5F7FA").pack(anchor="w")
        exp_frame = tk.Frame(self.card_frame, bg="#F5F7FA")
        exp_frame.pack(fill="x", pady=(0, 10))
        self.exp_month = tk.Entry(exp_frame, width=5)
        self.exp_month.pack(side="left")
        tk.Label(exp_frame, text="/", bg="#F5F7FA").pack(side="left", padx=5)
        self.exp_year = tk.Entry(exp_frame, width=5)
        self.exp_year.pack(side="left")
        
        tk.Label(self.card_frame, text="CVC", bg="#F5F7FA").pack(anchor="w")
        self.cvc = tk.Entry(self.card_frame, width=10, show="*")
        self.cvc.pack(pady=(0, 20))
        
        # Apply discount code
        tk.Label(self.master, text="Discount Code (Optional)", bg="#F5F7FA").pack()
        discount_frame = tk.Frame(self.master, bg="#F5F7FA")
        discount_frame.pack(padx=20, pady=(0, 20), fill="x")
        self.discount_code = tk.Entry(discount_frame, width=30)
        self.discount_code.pack(side="left", padx=(0, 10))
        tk.Button(discount_frame, text="Apply", bg="#4A90E2", fg="white", command=self.apply_discount).pack(side="left")
        
        self.discount_label = tk.Label(self.master, text="", bg="#F5F7FA", fg="#388E3C")
        self.discount_label.pack()
        
        # Buttons
        button_frame = tk.Frame(self.master, bg="#F5F7FA")
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Pay Now", bg="#4CAF50", fg="white", width=15, command=self.process_payment).pack(side="left", padx=10)
        tk.Button(button_frame, text="Cancel", bg="#E74C3C", fg="white", width=15, command=self.master.destroy).pack(side="left", padx=10)
    
    def apply_discount(self):
        """Apply discount code"""
        code = self.discount_code.get().strip()
        if not code:
            messagebox.showwarning("Discount", "Please enter a discount code")
            return
        
        from database import db_operations as dbops
        result = dbops.validate_discount_code(code, self.booking.get('total_amount', 0))
        
        if result.get('success'):
            discount_amount = result.get('discount_amount', 0)
            self.booking['discount_amount'] = discount_amount
            self.booking['original_amount'] = self.booking['total_amount']
            self.booking['total_amount'] -= discount_amount
            
            self.discount_label.config(text=f"Discount applied: -Rs {discount_amount}", fg="#388E3C")
            messagebox.showinfo("Success", f"Discount of Rs {discount_amount} applied!")
            
            # Apply discount use
            dbops.apply_discount_code(result.get('discount_id'))
        else:
            messagebox.showerror("Error", result.get('message', 'Invalid discount code'))
    
    def process_payment(self):
        """Process payment"""
        method = self.payment_method.get()
        
        if method == "card":
            # Validate card details
            card_num = self.card_number.get().strip()
            exp_m = self.exp_month.get().strip()
            exp_y = self.exp_year.get().strip()
            cvc_val = self.cvc.get().strip()
            
            if not all([card_num, exp_m, exp_y, cvc_val]):
                messagebox.showerror("Error", "Please fill in all card details")
                return
            
            validation = self.payment_service.validate_card_details(card_num, exp_m, exp_y, cvc_val)
            if not validation.get('valid'):
                messagebox.showerror("Invalid Card", "\n".join(validation.get('errors', [])))
                return
        
        # Try real Stripe payment, fallback to mock
        booking_ref = self.booking.get('booking_ref', 'unknown')
        amount = self.booking.get('total_amount', 0)
        
        # First try Stripe
        result = self.payment_service.create_payment_intent(amount, booking_ref)
        
        if not result.get('success'):
            # Fallback to mock payment
            result = self.payment_service.create_mock_payment(amount, booking_ref)
        
        if result.get('success'):
            # Update booking payment status
            from database import db_operations as dbops
            booking_id = self.booking.get('booking_id')
            dbops.update_payment_status(booking_id, 'completed')
            
            messagebox.showinfo("Success", f"Payment successful!\nPayment ID: {result.get('payment_id')}")
            
            if self.on_success:
                self.on_success(result)
            
            self.master.destroy()
        else:
            messagebox.showerror("Payment Failed", result.get('message', 'Payment processing failed'))
