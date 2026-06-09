import tkinter as tk
from tkinter import ttk, messagebox
from database import db_operations as dbops


class SupportWindow:
    def __init__(self, master, user=None):
        self.master = master
        self.user = user
        
        master.title("Customer Support")
        master.geometry("700x600")
        master.configure(bg="#F5F7FA")
        
        # Header
        header = tk.Frame(master, bg="#2D82B7")
        header.pack(fill="x", padx=0, pady=0)
        
        tk.Label(
            header,
            text="Customer Support",
            font=("Arial", 16, "bold"),
            bg="#2D82B7",
            fg="white"
        ).pack(side="left", padx=20, pady=15)
        
        tk.Button(
            header,
            text="Close",
            bg="#E74C3C",
            fg="white",
            command=master.destroy
        ).pack(side="right", padx=20, pady=10)
        
        # Main content
        content = tk.Frame(master, bg="#F5F7FA")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Tabs - Contact Form and Ticket History
        tab_control = ttk.Notebook(content)
        tab_control.pack(fill="both", expand=True)
        
        # Tab 1: Contact Form
        contact_tab = tk.Frame(tab_control, bg="#F5F7FA")
        tab_control.add(contact_tab, text="Submit Issue")
        self.create_contact_form(contact_tab)
        
        # Tab 2: Ticket History
        history_tab = tk.Frame(tab_control, bg="#F5F7FA")
        tab_control.add(history_tab, text="My Tickets")
        self.create_ticket_history(history_tab)
    
    def create_contact_form(self, parent):
        """Create support ticket submission form"""
        form = tk.Frame(parent, bg="#F5F7FA")
        form.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Category
        tk.Label(form, text="Category:", font=("Arial", 10), bg="#F5F7FA").pack(anchor="w", pady=(10, 0))
        self.category_var = tk.StringVar(value="General Inquiry")
        category_combo = ttk.Combobox(
            form,
            textvariable=self.category_var,
            values=["General Inquiry", "Booking Issue", "Payment Issue", "Refund Request", "Technical Issue", "Complaint"],
            state="readonly",
            width=40
        )
        category_combo.pack(fill="x", pady=5)
        
        # Subject
        tk.Label(form, text="Subject:", font=("Arial", 10), bg="#F5F7FA").pack(anchor="w", pady=(10, 0))
        self.subject_entry = tk.Entry(form, font=("Arial", 10))
        self.subject_entry.pack(fill="x", pady=5)
        
        # Message
        tk.Label(form, text="Message:", font=("Arial", 10), bg="#F5F7FA").pack(anchor="w", pady=(10, 0))
        self.message_text = tk.Text(form, height=12, font=("Arial", 10))
        self.message_text.pack(fill="both", expand=True, pady=5)
        
        # Buttons
        button_frame = tk.Frame(form, bg="#F5F7FA")
        button_frame.pack(fill="x", pady=10)
        
        tk.Button(
            button_frame,
            text="Submit Ticket",
            bg="#4CAF50",
            fg="white",
            command=self.submit_ticket,
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=5)
        
        tk.Button(
            button_frame,
            text="Clear",
            bg="#95A5A6",
            fg="white",
            command=self.clear_form,
            font=("Arial", 10)
        ).pack(side="left", padx=5)
    
    def create_ticket_history(self, parent):
        """Display user's support tickets"""
        # Table
        self.tickets_table = ttk.Treeview(
            parent,
            columns=("Ticket ID", "Category", "Subject", "Status", "Date"),
            show="headings",
            height=15
        )
        
        for col in ("Ticket ID", "Category", "Subject", "Status", "Date"):
            self.tickets_table.heading(col, text=col)
            if col == "Ticket ID":
                self.tickets_table.column(col, width=80)
            elif col == "Date":
                self.tickets_table.column(col, width=100)
            else:
                self.tickets_table.column(col, width=120)
        
        self.tickets_table.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Buttons
        button_frame = tk.Frame(parent, bg="#F5F7FA")
        button_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(
            button_frame,
            text="View Details",
            bg="#4A90E2",
            fg="white",
            command=self.view_ticket_details
        ).pack(side="left", padx=5)
        
        tk.Button(
            button_frame,
            text="Refresh",
            bg="#4CAF50",
            fg="white",
            command=self.refresh_tickets
        ).pack(side="left", padx=5)
        
        # Load tickets on tab creation
        self.refresh_tickets()
    
    def submit_ticket(self):
        """Submit a new support ticket"""
        category = self.category_var.get()
        subject = self.subject_entry.get().strip()
        message = self.message_text.get("1.0", tk.END).strip()
        
        # Validation
        if not subject:
            messagebox.showwarning("Validation", "Please enter a subject")
            return
        
        if not message or len(message) < 10:
            messagebox.showwarning("Validation", "Please enter a message (at least 10 characters)")
            return
        
        if not self.user:
            messagebox.showerror("Error", "User not logged in")
            return
        
        # Create ticket
        user_id = self.user.get('user_id')
        result = dbops.create_support_ticket(user_id, subject, message, category)
        
        if result.get('success'):
            messagebox.showinfo(
                "Success",
                f"Support ticket submitted successfully!\nTicket ID: {result.get('ticket_id')}\n\nOur team will respond within 24 hours."
            )
            self.clear_form()
            self.refresh_tickets()
        else:
            messagebox.showerror("Error", result.get('message', 'Failed to create ticket'))
    
    def clear_form(self):
        """Clear the contact form"""
        self.category_var.set("General Inquiry")
        self.subject_entry.delete(0, tk.END)
        self.message_text.delete("1.0", tk.END)
    
    def refresh_tickets(self):
        """Reload and display user's support tickets"""
        if not self.user:
            return
        
        # Clear existing rows
        for row in self.tickets_table.get_children():
            self.tickets_table.delete(row)
        
        # Load tickets from database
        user_id = self.user.get('user_id')
        tickets = dbops.get_user_support_tickets(user_id)
        
        for ticket in tickets:
            # Format date
            created_at = ticket.get('created_at', 'N/A')
            if created_at:
                created_at = created_at.split()[0]  # Get just the date part
            
            self.tickets_table.insert("", "end", iid=str(ticket['ticket_id']), values=(
                ticket.get('ticket_id'),
                ticket.get('category', 'N/A'),
                ticket.get('subject', 'N/A')[:30],  # Truncate long subjects
                ticket.get('status', 'open').upper(),
                created_at
            ))
    
    def view_ticket_details(self):
        """View details of a selected ticket"""
        selected = self.tickets_table.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a ticket")
            return
        
        ticket_id = int(selected[0])
        ticket = dbops.get_support_ticket_details(ticket_id)
        
        if not ticket:
            messagebox.showerror("Error", "Ticket not found")
            return
        
        # Build details window
        details_window = tk.Toplevel(self.master)
        details_window.title(f"Ticket #{ticket_id}")
        details_window.geometry("600x500")
        details_window.configure(bg="#F5F7FA")
        
        # Content
        content = tk.Frame(details_window, bg="#F5F7FA")
        content.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Header info
        tk.Label(
            content,
            text=f"Ticket ID: {ticket['ticket_id']}",
            font=("Arial", 12, "bold"),
            bg="#F5F7FA"
        ).pack(anchor="w")
        
        tk.Label(
            content,
            text=f"Status: {ticket['status'].upper()}",
            font=("Arial", 10),
            bg="#F5F7FA",
            fg="#4A90E2"
        ).pack(anchor="w", pady=(0, 10))
        
        tk.Label(
            content,
            text=f"Category: {ticket['category']}",
            font=("Arial", 10),
            bg="#F5F7FA"
        ).pack(anchor="w")
        
        tk.Label(
            content,
            text=f"Subject: {ticket['subject']}",
            font=("Arial", 10),
            bg="#F5F7FA"
        ).pack(anchor="w", pady=(0, 10))
        
        # Your message
        tk.Label(
            content,
            text="Your Message:",
            font=("Arial", 10, "bold"),
            bg="#F5F7FA"
        ).pack(anchor="w", pady=(10, 0))
        
        your_message = tk.Text(content, height=5, font=("Arial", 9), wrap="word")
        your_message.pack(fill="x", pady=5)
        your_message.insert("1.0", ticket.get('message', ''))
        your_message.config(state="disabled")
        
        # Response (if available)
        if ticket.get('response'):
            tk.Label(
                content,
                text="Support Team Response:",
                font=("Arial", 10, "bold"),
                bg="#F5F7FA",
                fg="#27AE60"
            ).pack(anchor="w", pady=(15, 0))
            
            response_text = tk.Text(content, height=5, font=("Arial", 9), wrap="word")
            response_text.pack(fill="x", pady=5)
            response_text.insert("1.0", ticket.get('response', ''))
            response_text.config(state="disabled")
            
            tk.Label(
                content,
                text=f"Responded on: {ticket.get('responded_at', 'N/A').split()[0] if ticket.get('responded_at') else 'N/A'}",
                font=("Arial", 9),
                bg="#F5F7FA",
                fg="#7F8C8D"
            ).pack(anchor="w")
        else:
            tk.Label(
                content,
                text="⏳ Awaiting response from support team...",
                font=("Arial", 10, "italic"),
                bg="#F5F7FA",
                fg="#E67E22"
            ).pack(anchor="w", pady=(15, 0))
        
        tk.Button(
            content,
            text="Close",
            bg="#95A5A6",
            fg="white",
            command=details_window.destroy
        ).pack(pady=15)
