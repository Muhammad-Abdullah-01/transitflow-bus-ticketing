import tkinter as tk
from tkinter import messagebox, ttk
import tkinter.font as tkFont
from database.db_operations import create_user, authenticate_user
from .user_dashboard import UserDashboard
from .admin_dashboard import AdminDashboard
from tkinter import Text, END


class LoginWindow:
    """Unified Login and Registration Window for Bus Ticketing System"""
    
    # Color Scheme
    PRIMARY_COLOR = "#1A73E8"          # Google Blue
    SECONDARY_COLOR = "#4285F4"        # Light Blue
    ACCENT_COLOR = "#FF6B6B"           # Coral Red
    TEXT_COLOR = "#202124"             # Dark Gray
    LIGHT_BG = "#F8F9FA"               # Very Light Gray
    WHITE = "#FFFFFF"
    ERROR_COLOR = "#D32F2F"             # Dark Red
    SUCCESS_COLOR = "#388E3C"           # Dark Green
    BORDER_COLOR = "#DADCE0"            # Light Gray
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Bus Ticketing System - Book Your Journey")
        self.root.geometry("500x700")
        self.root.configure(bg=self.LIGHT_BG)
        self.root.resizable(False, False)
        
        # Center window on screen
        self.center_window()
        
        # Setup fonts
        self.setup_fonts()
        
        # Configure styles
        self.setup_styles()

        self.login_frame = None
        self.register_frame = None
        self.current_user = None  # Store logged-in user info
        self.log_viewer = None  # Placeholder for log viewer widget
        self.create_login_frame()
    
    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def setup_fonts(self):
        """Setup custom fonts"""
        self.title_font = tkFont.Font(family="Segoe UI", size=26, weight="bold")
        self.heading_font = tkFont.Font(family="Segoe UI", size=14, weight="bold")
        self.label_font = tkFont.Font(family="Segoe UI", size=10, weight="bold")
        self.text_font = tkFont.Font(family="Segoe UI", size=10)
        self.small_font = tkFont.Font(family="Segoe UI", size=9)
    
    def setup_styles(self):
        """Setup custom widget styles"""
        pass

    def create_login_frame(self):
        """Create and display login frame"""
        if self.register_frame:
            self.register_frame.destroy()

        self.login_frame = tk.Frame(self.root, bg=self.LIGHT_BG)
        self.login_frame.pack(fill=tk.BOTH, expand=True)

        # Top Header Section
        header_frame = tk.Frame(self.login_frame, bg=self.PRIMARY_COLOR, height=100)
        header_frame.pack(fill=tk.X, pady=(0, 30))
        header_frame.pack_propagate(False)

        # App Logo/Title in Header
        title_label = tk.Label(
            header_frame,
            text="🚌",
            font=("Arial", 50),
            bg=self.PRIMARY_COLOR,
            fg=self.WHITE
        )
        title_label.pack(pady=(15, 5))

        title_text = tk.Label(
            header_frame,
            text="Bus Ticketing System",
            font=self.heading_font,
            bg=self.PRIMARY_COLOR,
            fg=self.WHITE
        )
        title_text.pack(pady=(0, 10))

        # Content Frame with scrolling capability
        canvas = tk.Canvas(self.login_frame, bg=self.LIGHT_BG, highlightthickness=0)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=40, pady=20)
        
        scrollbar = ttk.Scrollbar(self.login_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        content_frame = tk.Frame(canvas, bg=self.LIGHT_BG)
        canvas.create_window((0, 0), window=content_frame, anchor="nw")

        # Login Heading
        login_heading = tk.Label(
            content_frame,
            text="Welcome Back!",
            font=self.heading_font,
            bg=self.LIGHT_BG,
            fg=self.TEXT_COLOR
        )
        login_heading.pack(pady=(0, 5), anchor="w")

        subtitle = tk.Label(
            content_frame,
            text="Sign in to your account",
            font=self.small_font,
            bg=self.LIGHT_BG,
            fg="#5F6368"
        )
        subtitle.pack(pady=(0, 25), anchor="w")

        # Email Field
        email_label = tk.Label(
            content_frame,
            text="Email Address",
            font=self.label_font,
            bg=self.LIGHT_BG,
            fg=self.TEXT_COLOR
        )
        email_label.pack(anchor="w", pady=(15, 5))

        self.login_email = self.create_entry_field(content_frame)
        self.login_email.pack(fill=tk.X, pady=(0, 15))
        self.login_email.insert(0, "")

        # Password Field
        password_label = tk.Label(
            content_frame,
            text="Password",
            font=self.label_font,
            bg=self.LIGHT_BG,
            fg=self.TEXT_COLOR
        )
        password_label.pack(anchor="w", pady=(15, 5))

        self.login_password = self.create_entry_field(content_frame, show="*")
        self.login_password.pack(fill=tk.X, pady=(0, 25))

        # Login Button
        login_btn = tk.Button(
            content_frame,
            text="Sign In",
            bg=self.PRIMARY_COLOR,
            fg=self.WHITE,
            font=self.heading_font,
            height=2,
            border=0,
            cursor="hand2",
            command=self.login
        )
        login_btn.pack(fill=tk.X, pady=(10, 20))

        # Divider
        divider = tk.Frame(content_frame, bg=self.BORDER_COLOR, height=1)
        divider.pack(fill=tk.X, pady=20)

        # Forgot Password Link
        forgot_text = tk.Label(
            content_frame,
            text="Forgot password?",
            font=self.text_font,
            bg=self.LIGHT_BG,
            fg="#5F6368"
        )
        forgot_text.pack(pady=(0, 5))

        forgot_btn = tk.Button(
            content_frame,
            text="Reset Password",
            bg=self.LIGHT_BG,
            fg=self.PRIMARY_COLOR,
            font=self.label_font,
            border=0,
            cursor="hand2",
            command=self.show_password_reset
        )
        forgot_btn.pack(fill=tk.X, padx=50, pady=(0, 30))

        # Divider
        divider2 = tk.Frame(content_frame, bg=self.BORDER_COLOR, height=1)
        divider2.pack(fill=tk.X, pady=20)

        # Sign Up Link
        signup_text = tk.Label(
            content_frame,
            text="Don't have an account?",
            font=self.text_font,
            bg=self.LIGHT_BG,
            fg="#5F6368"
        )
        signup_text.pack(pady=(0, 10))

        signup_btn = tk.Button(
            content_frame,
            text="✏️ Create Account",
            font=("Arial", 11, "bold"),
            border=0,
            cursor="hand2",
            command=self.create_register_frame
        )
        signup_btn.pack(fill=tk.X, pady=10)
        
        # Update scroll region
        content_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))

    def create_register_frame(self):
        """Create and display registration frame"""
        if self.login_frame:
            self.login_frame.destroy()

        self.register_frame = tk.Frame(self.root, bg=self.LIGHT_BG)
        self.register_frame.pack(fill=tk.BOTH, expand=True)

        # Top Header Section
        header_frame = tk.Frame(self.register_frame, bg=self.SECONDARY_COLOR, height=100)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        header_frame.pack_propagate(False)

        title_label = tk.Label(
            header_frame,
            text="🚌",
            font=("Arial", 50),
            bg=self.SECONDARY_COLOR,
            fg=self.WHITE
        )
        title_label.pack(pady=(10, 0))

        title_text = tk.Label(
            header_frame,
            text="Create Your Account",
            font=self.heading_font,
            bg=self.SECONDARY_COLOR,
            fg=self.WHITE
        )
        title_text.pack(pady=(5, 10))

        # Content Frame with padding
        content_frame = tk.Canvas(self.register_frame, bg=self.LIGHT_BG, highlightthickness=0)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30)

        # Scrollable frame
        scroll_frame = tk.Frame(content_frame, bg=self.LIGHT_BG)
        content_frame.create_window((0, 0), window=scroll_frame, anchor="nw")

        # Name Field
        self.create_label(scroll_frame, "Full Name")
        self.reg_name = self.create_entry_field(scroll_frame)
        self.reg_name.pack(fill=tk.X, pady=(0, 12))

        # Email Field
        self.create_label(scroll_frame, "Email Address")
        self.reg_email = self.create_entry_field(scroll_frame)
        self.reg_email.pack(fill=tk.X, pady=(0, 12))

        # Phone Field
        self.create_label(scroll_frame, "Phone Number")
        self.reg_phone = self.create_entry_field(scroll_frame)
        self.reg_phone.pack(fill=tk.X, pady=(0, 12))

        # Password Field
        self.create_label(scroll_frame, "Password")
        self.reg_password = self.create_entry_field(scroll_frame, show="*")
        self.reg_password.pack(fill=tk.X, pady=(0, 12))

        # Password Help Text
        help_text = tk.Label(
            scroll_frame,
            text="At least 6 characters",
            font=self.small_font,
            bg=self.LIGHT_BG,
            fg="#5F6368"
        )
        help_text.pack(anchor="w", pady=(0, 12))

        # Confirm Password Field
        self.create_label(scroll_frame, "Confirm Password")
        self.reg_confirm_password = self.create_entry_field(scroll_frame, show="*")
        self.reg_confirm_password.pack(fill=tk.X, pady=(0, 25))

        # Register Button
        register_btn = tk.Button(
            scroll_frame,
            text="Create Account",
            bg=self.PRIMARY_COLOR,
            fg=self.WHITE,
            font=self.heading_font,
            height=2,
            border=0,
            cursor="hand2",
            command=self.register
        )
        register_btn.pack(fill=tk.X, pady=(10, 15))

        # Back to Login Button
        back_btn = tk.Button(
            scroll_frame,
            text="Back to Login",
            bg=self.LIGHT_BG,
            fg=self.PRIMARY_COLOR,
            font=self.label_font,
            border=0,
            cursor="hand2",
            command=self.create_login_frame
        )
        back_btn.pack(fill=tk.X, padx=50, pady=(0, 20))

        scroll_frame.update_idletasks()
        content_frame.config(scrollregion=content_frame.bbox("all"))

    def login(self):
        """Handle user login with database integration"""
        email = self.login_email.get().strip()
        password = self.login_password.get()

        if not email or not password:
            self.show_error("Please enter both email and password")
            return

        # Call db_operations authenticate_user function
        result = authenticate_user(email, password)
        
        if result.get('success'):
            user = result.get('user')
            self.current_user = user
            self.show_success(f"Welcome {user.get('name', 'User')}!")
            self.login_email.delete(0, tk.END)
            self.login_password.delete(0, tk.END)
            # Fetch and show notifications for the user before opening dashboard
            try:
                from database import db_operations as dbops
                notifications = dbops.get_user_notifications(user.get('user_id'))
                if notifications:
                    self.show_notifications_window(notifications)
            except Exception as e:
                print(f"Error fetching notifications: {e}")

            # Open appropriate dashboard based on user role
            dashboard_window = tk.Toplevel(self.root)
            if user.get('role') == 'admin':
                AdminDashboard(dashboard_window, user)
            else:
                UserDashboard(dashboard_window, user)
            self.root.withdraw()
        else:
            self.show_error(result.get('message', 'Invalid credentials'))

    def register(self):
        """Handle user registration with database integration"""
        name = self.reg_name.get().strip()
        email = self.reg_email.get().strip()
        phone = self.reg_phone.get().strip()
        password = self.reg_password.get()
        confirm_password = self.reg_confirm_password.get()

        # Validation
        if not all([name, email, phone, password, confirm_password]):
            self.show_error("All fields are required")
            return

        if len(name) < 3:
            self.show_error("Name must be at least 3 characters")
            return

        if '@' not in email:
            self.show_error("Please enter a valid email address")
            return

        if len(phone) < 10:
            self.show_error("Phone number must be at least 10 digits")
            return

        if password != confirm_password:
            self.show_error("Passwords do not match!")
            return

        if len(password) < 6:
            self.show_error("Password must be at least 6 characters")
            return

        # Call db_operations create_user function
        result = create_user(name, email, phone, password, role='customer')
        
        if result.get('success'):
            self.show_success(f"Account created successfully!\nYour User ID: {result.get('user_id')}")
            # Clear fields and return to login
            self.reg_name.delete(0, tk.END)
            self.reg_email.delete(0, tk.END)
            self.reg_phone.delete(0, tk.END)
            self.reg_password.delete(0, tk.END)
            self.reg_confirm_password.delete(0, tk.END)
            self.create_login_frame()
        else:
            self.show_error(result.get('message', 'Could not create account'))

    def create_entry_field(self, parent, show=None):
        """Create a styled entry field"""
        entry = tk.Entry(
            parent,
            font=self.text_font,
            fg=self.TEXT_COLOR,
            bg=self.WHITE,
            border=0,
            relief=tk.FLAT,
            show=show
        )
        
        # Add border effect with a frame
        border_frame = tk.Frame(parent, bg=self.BORDER_COLOR, height=1)
        
        def on_focus_in(event):
            border_frame.config(bg=self.PRIMARY_COLOR)
        
        def on_focus_out(event):
            border_frame.config(bg=self.BORDER_COLOR)
        
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        
        # Pack entry with underline effect
        entry.pack(fill=tk.X, ipady=10)
        border_frame.pack(fill=tk.X, pady=(0, 12))
        
        return entry
    
    def create_label(self, parent, text):
        """Create a styled label"""
        label = tk.Label(
            parent,
            text=text,
            font=self.label_font,
            bg=self.LIGHT_BG,
            fg=self.TEXT_COLOR
        )
        label.pack(anchor="w", pady=(12, 5))
        return label
    
    def show_error(self, message):
        """Show error message with custom styling"""
        messagebox.showerror("Error", message)
    
    def show_success(self, message):
        """Show success message with custom styling"""
        messagebox.showinfo("Success", message)
    
    def show_password_reset(self):
        """Open forgot password window"""
        from .forgot_password_window import ForgotPasswordWindow
        
        reset_window = tk.Toplevel(self.root)
        ForgotPasswordWindow(reset_window)

    def run(self):
        """Start the GUI application"""
        self.root.mainloop()

    def show_notifications_window(self, notifications):
        """Show a modal window listing notifications for the user."""
        win = tk.Toplevel(self.root)
        win.title("Notifications")
        win.geometry("600x400")
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text="Notifications", font=self.heading_font).pack(pady=10)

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
                tree.insert('', 'end', values=("Reminder", msg, when))
            elif n.get('type') == 'change':
                ct = n.get('change_type')
                msg = f"Schedule change ({ct}): {n.get('old_value')} → {n.get('new_value')} (Booking: {n.get('booking_ref')})"
                when = n.get('created_at')
                tree.insert('', 'end', values=("Change", msg, when))

        btn_frame = tk.Frame(win)
        btn_frame.pack(fill=tk.X, pady=8)

        def dismiss():
            win.grab_release()
            win.destroy()

        tk.Button(btn_frame, text="Dismiss", command=dismiss, bg=self.PRIMARY_COLOR, fg=self.WHITE).pack(side=tk.RIGHT, padx=10)

