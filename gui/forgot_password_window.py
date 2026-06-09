import tkinter as tk
from tkinter import ttk, messagebox
import secrets
from database import db_operations as dbops
from services.email_service import EmailService


class ForgotPasswordWindow:
    def __init__(self, master):
        self.master = master
        self.master.title("Reset Password")
        self.master.geometry("500x400")
        self.master.configure(bg="#F5F7FA")
        self.master.resizable(False, False)
        
        self.step = 1  # 1: Enter email, 2: Verify token, 3: Set new password
        
        self.create_step1_ui()
    
    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.master.winfo_children():
            widget.destroy()
    
    def create_step1_ui(self):
        """Step 1: Enter Email"""
        self.clear_window()
        
        # Header
        header = tk.Frame(self.master, bg="#2D82B7", height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Password Reset",
            font=("Arial", 16, "bold"),
            bg="#2D82B7",
            fg="white"
        ).pack(side="left", padx=20, pady=15)
        
        # Content
        content = tk.Frame(self.master, bg="#F5F7FA")
        content.pack(fill="both", expand=True, padx=30, pady=30)
        
        tk.Label(
            content,
            text="Step 1: Enter Your Email",
            font=("Arial", 14, "bold"),
            bg="#F5F7FA"
        ).pack(anchor="w", pady=(0, 20))
        
        tk.Label(
            content,
            text="Enter the email address associated with your account.",
            font=("Arial", 10),
            bg="#F5F7FA",
            fg="#666"
        ).pack(anchor="w", pady=(0, 15))
        
        tk.Label(content, text="Email:", bg="#F5F7FA", font=("Arial", 10, "bold")).pack(anchor="w")
        self.email_entry = tk.Entry(content, font=("Arial", 11), width=40)
        self.email_entry.pack(fill="x", pady=(5, 20))
        self.email_entry.focus()
        
        # Buttons
        button_frame = tk.Frame(content, bg="#F5F7FA")
        button_frame.pack(fill="x", pady=20)
        
        tk.Button(
            button_frame,
            text="Send Reset Email",
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold"),
            command=self.send_reset_email
        ).pack(side="left", padx=5)
        
        tk.Button(
            button_frame,
            text="Back to Login",
            bg="#95A5A6",
            fg="white",
            font=("Arial", 11),
            command=self.master.destroy
        ).pack(side="left", padx=5)
    
    def send_reset_email(self):
        """Send password reset email"""
        email = self.email_entry.get().strip()
        
        if not email:
            messagebox.showwarning("Validation", "Please enter your email address")
            return
        
        # Check if user exists
        user = dbops.get_user_by_email(email)
        if not user:
            messagebox.showerror("Error", "No account found with this email address")
            return
        
        try:
            # Generate secure token
            token = secrets.token_urlsafe(32)
            
            # Store token in database
            result = dbops.create_password_reset_token(email, token, expiry_hours=24)
            
            if not result.get('success'):
                messagebox.showerror("Error", result.get('message'))
                return
            
            # Send email with token
            EmailService.send_password_reset(
                email,
                user.get('name'),
                token
            )
            
            messagebox.showinfo(
                "Email Sent",
                f"Password reset instructions have been sent to {email}\n\n"
                "Check your email for the reset link (expires in 24 hours)"
            )
            
            # Move to step 2: Enter token
            self.step = 2
            self.create_step2_ui(email, token)
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send email: {str(e)}")
    
    def create_step2_ui(self, email, token):
        """Step 2: Verify Token"""
        self.clear_window()
        
        # Header
        header = tk.Frame(self.master, bg="#2D82B7", height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Password Reset",
            font=("Arial", 16, "bold"),
            bg="#2D82B7",
            fg="white"
        ).pack(side="left", padx=20, pady=15)
        
        # Content
        content = tk.Frame(self.master, bg="#F5F7FA")
        content.pack(fill="both", expand=True, padx=30, pady=30)
        
        tk.Label(
            content,
            text="Step 2: Verify Token",
            font=("Arial", 14, "bold"),
            bg="#F5F7FA"
        ).pack(anchor="w", pady=(0, 20))
        
        tk.Label(
            content,
            text="Enter the verification token sent to your email,\nor proceed directly to set new password:",
            font=("Arial", 10),
            bg="#F5F7FA",
            fg="#666"
        ).pack(anchor="w", pady=(0, 15))
        
        tk.Label(content, text="Verification Token (optional):", bg="#F5F7FA", font=("Arial", 10, "bold")).pack(anchor="w")
        token_entry = tk.Entry(content, font=("Arial", 11), width=40)
        token_entry.pack(fill="x", pady=(5, 20))
        
        # Buttons
        button_frame = tk.Frame(content, bg="#F5F7FA")
        button_frame.pack(fill="x", pady=20)
        
        tk.Button(
            button_frame,
            text="Proceed to Reset",
            bg="#4A90E2",
            fg="white",
            font=("Arial", 11, "bold"),
            command=lambda: self.verify_token(token, email)
        ).pack(side="left", padx=5)
        
        tk.Button(
            button_frame,
            text="Back",
            bg="#95A5A6",
            fg="white",
            font=("Arial", 11),
            command=self.create_step1_ui
        ).pack(side="left", padx=5)
    
    def verify_token(self, token, email):
        """Verify the reset token"""
        result = dbops.verify_reset_token(token)
        
        if result.get('success'):
            self.step = 3
            self.create_step3_ui(token, result.get('name'))
        else:
            messagebox.showerror("Error", result.get('message'))
    
    def create_step3_ui(self, token, user_name):
        """Step 3: Set New Password"""
        self.clear_window()
        
        # Header
        header = tk.Frame(self.master, bg="#2D82B7", height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Password Reset",
            font=("Arial", 16, "bold"),
            bg="#2D82B7",
            fg="white"
        ).pack(side="left", padx=20, pady=15)
        
        # Content
        content = tk.Frame(self.master, bg="#F5F7FA")
        content.pack(fill="both", expand=True, padx=30, pady=30)
        
        tk.Label(
            content,
            text=f"Step 3: Set New Password",
            font=("Arial", 14, "bold"),
            bg="#F5F7FA"
        ).pack(anchor="w", pady=(0, 10))
        
        tk.Label(
            content,
            text=f"Hi {user_name}, please enter your new password:",
            font=("Arial", 10),
            bg="#F5F7FA",
            fg="#666"
        ).pack(anchor="w", pady=(0, 20))
        
        # New password
        tk.Label(content, text="New Password:", bg="#F5F7FA", font=("Arial", 10, "bold")).pack(anchor="w")
        new_pass_entry = tk.Entry(content, font=("Arial", 11), width=40, show="•")
        new_pass_entry.pack(fill="x", pady=(5, 15))
        
        # Confirm password
        tk.Label(content, text="Confirm Password:", bg="#F5F7FA", font=("Arial", 10, "bold")).pack(anchor="w")
        confirm_pass_entry = tk.Entry(content, font=("Arial", 11), width=40, show="•")
        confirm_pass_entry.pack(fill="x", pady=(5, 25))
        
        # Buttons
        button_frame = tk.Frame(content, bg="#F5F7FA")
        button_frame.pack(fill="x", pady=20)
        
        def reset_password():
            new_pass = new_pass_entry.get()
            confirm_pass = confirm_pass_entry.get()
            
            # Validation
            if not new_pass:
                messagebox.showwarning("Validation", "Please enter a new password")
                return
            
            if len(new_pass) < 6:
                messagebox.showwarning("Validation", "Password must be at least 6 characters long")
                return
            
            if new_pass != confirm_pass:
                messagebox.showerror("Error", "Passwords do not match")
                return
            
            # Reset password with token
            result = dbops.reset_password_with_token(token, new_pass)
            
            if result.get('success'):
                messagebox.showinfo(
                    "Success",
                    "Your password has been reset successfully!\n\n"
                    "You can now login with your new password."
                )
                self.master.destroy()
            else:
                messagebox.showerror("Error", result.get('message'))
        
        tk.Button(
            button_frame,
            text="Reset Password",
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold"),
            command=reset_password
        ).pack(side="left", padx=5)
        
        tk.Button(
            button_frame,
            text="Cancel",
            bg="#E74C3C",
            fg="white",
            font=("Arial", 11),
            command=self.master.destroy
        ).pack(side="left", padx=5)
