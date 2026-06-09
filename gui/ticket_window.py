import tkinter as tk

class TicketWindow:
    def __init__(self, master, booking):
        self.master = master
        self.booking = booking

        master.title("E-Ticket")
        master.geometry("350x400")
        master.configure(bg="#FFFFFF")

        tk.Label(
            master,
            text="E-Ticket",
            font=("Arial", 20, "bold"),
            bg="#FFFFFF"
        ).pack(pady=10)

        info = tk.Frame(master, bg="#FFFFFF")
        info.pack(pady=10)

        origin = booking.get('origin')
        destination = booking.get('destination')
        date = booking.get('date') or booking.get('departure_date')
        time = booking.get('time') or booking.get('departure_time')
        seats = booking.get('seats') or []
        total = booking.get('total') or booking.get('total_amount')

        # seats may be list of dicts from DB; normalize to strings
        seat_list = []
        for s in seats:
            if isinstance(s, dict):
                seat_list.append(s.get('seat_number'))
            else:
                seat_list.append(s)

        tk.Label(info, text=f"Bus: {origin} → {destination}",
                 font=("Arial", 12), bg="#FFFFFF").pack(anchor="w")
        tk.Label(info, text=f"Date: {date}",
                 font=("Arial", 12), bg="#FFFFFF").pack(anchor="w")
        tk.Label(info, text=f"Time: {time}",
                 font=("Arial", 12), bg="#FFFFFF").pack(anchor="w")
        tk.Label(info, text=f"Seats: {', '.join(seat_list)}",
                 font=("Arial", 12), bg="#FFFFFF").pack(anchor="w")

        tk.Label(
            info,
            text=f"Total Price: Rs {total}",
            font=("Arial", 14, "bold"),
            fg="#2D82B7",
            bg="#FFFFFF"
        ).pack(pady=10)

        tk.Button(
            master,
            text="Close",
            bg="#4A90E2",
            fg="white",
            command=master.destroy
        ).pack(pady=15)
