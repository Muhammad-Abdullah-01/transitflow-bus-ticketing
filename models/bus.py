"""
Bus and Route Models - Represents buses, routes, and schedules
"""

from datetime import datetime, date, time


class Route:
    """Route class representing a bus route from origin to destination"""
    
    def __init__(self, route_id, origin, destination, distance_km, base_price, created_at=None):
        self.route_id = route_id
        self.origin = origin
        self.destination = destination
        self.distance_km = distance_km
        self.base_price = base_price
        self.created_at = created_at or datetime.now()
    
    def __repr__(self):
        return f"Route(id={self.route_id}, {self.origin}→{self.destination}, {self.distance_km}km, Base: Rs.{self.base_price})"
    
    def to_dict(self):
        """Convert route object to dictionary"""
        return {
            'route_id': self.route_id,
            'origin': self.origin,
            'destination': self.destination,
            'distance_km': self.distance_km,
            'base_price': self.base_price,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Bus:
    """Bus class representing a physical bus vehicle"""
    
    def __init__(self, bus_id, bus_number, bus_type, total_seats, status='active'):
        self.bus_id = bus_id
        self.bus_number = bus_number
        self.bus_type = bus_type  # 'AC Sleeper', 'AC Seater', 'Non-AC', etc.
        self.total_seats = total_seats
        self.status = status  # 'active', 'maintenance', 'inactive'
    
    def __repr__(self):
        return f"Bus(id={self.bus_id}, {self.bus_number}, {self.bus_type}, {self.total_seats} seats)"
    
    def to_dict(self):
        """Convert bus object to dictionary"""
        return {
            'bus_id': self.bus_id,
            'bus_number': self.bus_number,
            'bus_type': self.bus_type,
            'total_seats': self.total_seats,
            'status': self.status
        }


class Schedule:
    """Schedule class representing a scheduled bus journey"""
    
    def __init__(self, schedule_id, route_id, bus_id, departure_date, departure_time, 
                 arrival_time, price, available_seats, status='scheduled'):
        self.schedule_id = schedule_id
        self.route_id = route_id
        self.bus_id = bus_id
        self.departure_date = departure_date  # date object
        self.departure_time = departure_time  # time object
        self.arrival_time = arrival_time      # time object
        self.price = price
        self.available_seats = available_seats
        self.status = status  # 'scheduled', 'cancelled', 'completed'
    
    def __repr__(self):
        return f"Schedule(id={self.schedule_id}, {self.departure_date} {self.departure_time}, {self.available_seats} seats available)"
    
    def is_available(self, seats_needed=1):
        """Check if enough seats are available"""
        return self.available_seats >= seats_needed
    
    def to_dict(self):
        """Convert schedule object to dictionary"""
        return {
            'schedule_id': self.schedule_id,
            'route_id': self.route_id,
            'bus_id': self.bus_id,
            'departure_date': self.departure_date.isoformat() if isinstance(self.departure_date, date) else self.departure_date,
            'departure_time': str(self.departure_time),
            'arrival_time': str(self.arrival_time),
            'price': self.price,
            'available_seats': self.available_seats,
            'status': self.status
        }
