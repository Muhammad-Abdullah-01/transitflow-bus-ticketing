"""
Profile Window - User profile management
"""

import tkinter as tk
from tkinter import messagebox


class ProfileWindow:
    """Window for user profile management"""
    
    def __init__(self, master, user):
        self.master = master
        self.user = user
        
        self.master.title("My Profile")
        self.master.geometry("450x500")
        self.master.configure(bg="#F5F7FA")
        
        # Header
        tk.Label(
            self.master,
            text="My Profile",
            font=("Arial", 18, "bold"),
            bg="#F5F7FA"
        ).pack(pady=20)
        
        # Profile info frame
        info_frame = tk.LabelFrame(self.master, text="Personal Information", bg="#F5F7FA", padx=15, pady=15)
        info_frame.pack(padx=20, pady=10, fill="both")
        
        tk.Label(info_frame, text="Name:", bg="#F5F7FA", font=("Arial", 10)).grid(row=0, column=0, sticky="w", pady=10)
        self.name_entry = tk.Entry(info_frame, width=30)
        self.name_entry.insert(0, user.get('name', ''))
        self.name_entry.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(info_frame, text="Email:", bg="#F5F7FA", font=("Arial", 10)).grid(row=1, column=0, sticky="w", pady=10)
        tk.Label(info_frame, text=user.get('email', 'N/A'), bg="#F5F7FA", font=("Arial", 10)).grid(row=1, column=1, sticky="w", padx=10, pady=10)
        
        tk.Label(info_frame, text="Phone:", bg="#F5F7FA", font=("Arial", 10)).grid(row=2, column=0, sticky="w", pady=10)
        self.phone_entry = tk.Entry(info_frame, width=30)
        self.phone_entry.insert(0, user.get('phone', ''))
        self.phone_entry.grid(row=2, column=1, padx=10, pady=10)
        
        tk.Label(info_frame, text="User ID:", bg="#F5F7FA", font=("Arial", 10)).grid(row=3, column=0, sticky="w", pady=10)
        tk.Label(info_frame, text=str(user.get('user_id', 'N/A')), bg="#F5F7FA", font=("Arial", 10)).grid(row=3, column=1, sticky="w", padx=10, pady=10)
        
        # Password change frame
        password_frame = tk.LabelFrame(self.master, text="Change Password", bg="#F5F7FA", padx=15, pady=15)
        password_frame.pack(padx=20, pady=10, fill="both")
        
        tk.Label(password_frame, text="Current Password:", bg="#F5F7FA", font=("Arial", 10)).grid(row=0, column=0, sticky="w", pady=10)
        self.current_pass = tk.Entry(password_frame, width=30, show="*")
        self.current_pass.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(password_frame, text="New Password:", bg="#F5F7FA", font=("Arial", 10)).grid(row=1, column=0, sticky="w", pady=10)
        self.new_pass = tk.Entry(password_frame, width=30, show="*")
        self.new_pass.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(password_frame, text="Confirm Password:", bg="#F5F7FA", font=("Arial", 10)).grid(row=2, column=0, sticky="w", pady=10)
        self.confirm_pass = tk.Entry(password_frame, width=30, show="*")
        self.confirm_pass.grid(row=2, column=1, padx=10, pady=10)
        
        # Buttons
        button_frame = tk.Frame(self.master, bg="#F5F7FA")
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Save Changes", bg="#4CAF50", fg="white", width=15, command=self.save_changes).pack(side="left", padx=10)
        tk.Button(button_frame, text="Close", bg="#E74C3C", fg="white", width=15, command=self.master.destroy).pack(side="left", padx=10)
    
    def save_changes(self):
        """Save profile changes"""
        from database.db_operations import update_user_profile, update_password
        
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        current_pass = self.current_pass.get()
        new_pass = self.new_pass.get()
        confirm_pass = self.confirm_pass.get()
        
        # Update profile info
        if name or phone:
            result = update_user_profile(self.user.get('user_id'), name if name else None, phone if phone else None)
            if result.get('success'):
                messagebox.showinfo("Success", "Profile updated successfully")
            else:
                messagebox.showerror("Error", result.get('message', 'Failed to update profile'))
        
        # Update password
        if current_pass and new_pass:
            if new_pass != confirm_pass:
                messagebox.showerror("Error", "Passwords do not match")
                return
            
            if len(new_pass) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters")
                return
            
            result = update_password(self.user.get('user_id'), current_pass, new_pass)
            if result.get('success'):
                messagebox.showinfo("Success", "Password updated successfully")
                self.current_pass.delete(0, tk.END)
                self.new_pass.delete(0, tk.END)
                self.confirm_pass.delete(0, tk.END)
            else:
                messagebox.showerror("Error", result.get('message', 'Failed to update password'))
