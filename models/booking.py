"""
Booking Models - Represents bookings, seats, and passenger information
"""

from datetime import datetime


class Passenger:
    """Passenger class representing a single passenger in a booking"""
    
    def __init__(self, passenger_name, passenger_age, seat_number):
        self.passenger_name = passenger_name
        self.passenger_age = passenger_age
        self.seat_number = seat_number
    
    def __repr__(self):
        return f"Passenger(name='{self.passenger_name}', age={self.passenger_age}, seat={self.seat_number})"
    
    def to_dict(self):
        """Convert passenger to dictionary"""
        return {
            'passenger_name': self.passenger_name,
            'passenger_age': self.passenger_age,
            'seat_number': self.seat_number
        }


class Seat:
    """Seat class representing a bus seat"""
    
    def __init__(self, seat_id, schedule_id, seat_number, booking_id=None, passenger_name=None, passenger_age=None):
        self.seat_id = seat_id
        self.schedule_id = schedule_id
        self.seat_number = seat_number
        self.booking_id = booking_id
        self.passenger_name = passenger_name
        self.passenger_age = passenger_age
        self.is_booked = booking_id is not None
    
    def __repr__(self):
        status = "BOOKED" if self.is_booked else "AVAILABLE"
        return f"Seat(number={self.seat_number}, {status})"
    
    def to_dict(self):
        """Convert seat to dictionary"""
        return {
            'seat_id': self.seat_id,
            'schedule_id': self.schedule_id,
            'seat_number': self.seat_number,
            'booking_id': self.booking_id,
            'passenger_name': self.passenger_name,
            'passenger_age': self.passenger_age,
            'is_booked': self.is_booked
        }


class Booking:
    """Booking class representing a bus ticket booking"""
    
    def __init__(self, booking_id, user_id, schedule_id, booking_ref, num_seats, 
                 total_amount, passengers=None, payment_status='pending', 
                 booking_status='confirmed', booking_date=None):
        self.booking_id = booking_id
        self.user_id = user_id
        self.schedule_id = schedule_id
        self.booking_ref = booking_ref  # Unique booking reference like BUS20241201120000001
        self.num_seats = num_seats
        self.total_amount = total_amount
        self.passengers = passengers or []  # List of Passenger objects
        self.payment_status = payment_status  # 'pending', 'completed', 'failed', 'refunded'
        self.booking_status = booking_status  # 'confirmed', 'cancelled', 'completed'
        self.booking_date = booking_date or datetime.now()
    
    def __repr__(self):
        return f"Booking(id={self.booking_id}, ref={self.booking_ref}, {self.num_seats} seats, Rs.{self.total_amount})"
    
    def is_confirmed(self):
        """Check if booking is confirmed"""
        return self.booking_status == 'confirmed'
    
    def is_paid(self):
        """Check if payment is completed"""
        return self.payment_status == 'completed'
    
    def is_cancelled(self):
        """Check if booking is cancelled"""
        return self.booking_status == 'cancelled'
    
    def add_passenger(self, passenger):
        """Add a passenger to the booking"""
        if len(self.passengers) < self.num_seats:
            self.passengers.append(passenger)
            return True
        return False
    
    def get_passenger_count(self):
        """Get count of passengers added"""
        return len(self.passengers)
    
    def to_dict(self):
        """Convert booking to dictionary"""
        return {
            'booking_id': self.booking_id,
            'user_id': self.user_id,
            'schedule_id': self.schedule_id,
            'booking_ref': self.booking_ref,
            'num_seats': self.num_seats,
            'total_amount': self.total_amount,
            'passengers': [p.to_dict() for p in self.passengers],
            'payment_status': self.payment_status,
            'booking_status': self.booking_status,
            'booking_date': self.booking_date.isoformat() if self.booking_date else None
        }
    
    @staticmethod
    def from_dict(data):
        """Create Booking object from dictionary"""
        passengers = [
            Passenger(**p) for p in data.get('passengers', [])
        ]
        return Booking(
            booking_id=data.get('booking_id'),
            user_id=data.get('user_id'),
            schedule_id=data.get('schedule_id'),
            booking_ref=data.get('booking_ref'),
            num_seats=data.get('num_seats'),
            total_amount=data.get('total_amount'),
            passengers=passengers,
            payment_status=data.get('payment_status', 'pending'),
            booking_status=data.get('booking_status', 'confirmed'),
            booking_date=data.get('booking_date')
        )
