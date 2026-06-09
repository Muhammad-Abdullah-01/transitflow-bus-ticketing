class BookingManager:
    def __init__(self):
        self._bookings = []
        self._next_id = 1

    def add_booking(self, bus, seats):
        total = len(seats) * bus.price

        booking = {
            "id": self._next_id,
            "origin": bus.origin,
            "destination": bus.destination,
            "date": bus.date,
            "time": bus.time,
            "seats": seats,
            "total": total
        }

        self._next_id += 1
        self._bookings.append(booking)
        return booking

    def get_bookings(self):
        return self._bookings

    def cancel_booking(self, booking_id):
        self._bookings = [b for b in self._bookings if b["id"] != booking_id]
