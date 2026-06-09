import tkinter as tk
from tkinter import messagebox


class AdminPanel(tk.Tk):
    """Admin Panel GUI for managing routes, schedules, and ticket prices."""

    def __init__(self):
        super().__init__()
        self.title("Admin Panel")
        self.geometry("400x400")

        # Create buttons for admin actions
        tk.Label(self, text="Admin Panel", font=("Arial", 16)).pack(pady=10)

        tk.Button(self, text="Add Route", command=self.add_route).pack(fill="x", padx=20, pady=5)
        tk.Button(self, text="Update Route", command=self.update_route).pack(fill="x", padx=20, pady=5)
        tk.Button(self, text="Delete Route", command=self.delete_route).pack(fill="x", padx=20, pady=5)

        tk.Button(self, text="Add Schedule", command=self.add_schedule).pack(fill="x", padx=20, pady=5)
        tk.Button(self, text="Update Schedule", command=self.update_schedule).pack(fill="x", padx=20, pady=5)
        tk.Button(self, text="Delete Schedule", command=self.delete_schedule).pack(fill="x", padx=20, pady=5)

        tk.Button(self, text="Add Ticket Price", command=self.add_ticket_price).pack(fill="x", padx=20, pady=5)
        tk.Button(self, text="Update Ticket Price", command=self.update_ticket_price).pack(fill="x", padx=20, pady=5)
        tk.Button(self, text="Delete Ticket Price", command=self.delete_ticket_price).pack(fill="x", padx=20, pady=5)

        tk.Button(self, text="Exit", command=self.destroy).pack(fill="x", padx=20, pady=10)

    def add_route(self):
        messagebox.showinfo("Add Route", "Add Route functionality not implemented yet.")

    def update_route(self):
        messagebox.showinfo("Update Route", "Update Route functionality not implemented yet.")

    def delete_route(self):
        messagebox.showinfo("Delete Route", "Delete Route functionality not implemented yet.")

    def add_schedule(self):
        messagebox.showinfo("Add Schedule", "Add Schedule functionality not implemented yet.")

    def update_schedule(self):
        messagebox.showinfo("Update Schedule", "Update Schedule functionality not implemented yet.")

    def delete_schedule(self):
        messagebox.showinfo("Delete Schedule", "Delete Schedule functionality not implemented yet.")

    def add_ticket_price(self):
        messagebox.showinfo("Add Ticket Price", "Add Ticket Price functionality not implemented yet.")

    def update_ticket_price(self):
        messagebox.showinfo("Update Ticket Price", "Update Ticket Price functionality not implemented yet.")

    def delete_ticket_price(self):
        messagebox.showinfo("Delete Ticket Price", "Delete Ticket Price functionality not implemented yet.")


if __name__ == "__main__":
    app = AdminPanel()
    app.mainloop()
