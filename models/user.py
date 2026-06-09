"""
User Model - Represents a user in the bus ticketing system
"""

from datetime import datetime


class User:
    """User class representing customers and admins"""
    
    def __init__(self, user_id, name, email, phone, password_hash, role='customer', created_at=None):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.phone = phone
        self.password_hash = password_hash
        self.role = role  # 'customer' or 'admin'
        self.created_at = created_at or datetime.now()
    
    def __repr__(self):
        return f"User(id={self.user_id}, name='{self.name}', email='{self.email}', role='{self.role}')"
    
    def is_admin(self):
        """Check if user is an admin"""
        return self.role == 'admin'
    
    def is_customer(self):
        """Check if user is a customer"""
        return self.role == 'customer'
    
    def to_dict(self):
        """Convert user object to dictionary"""
        return {
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'password_hash': self.password_hash,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @staticmethod
    def from_dict(data):
        """Create User object from dictionary"""
        return User(
            user_id=data.get('user_id'),
            name=data.get('name'),
            email=data.get('email'),
            phone=data.get('phone'),
            password_hash=data.get('password_hash'),
            role=data.get('role', 'customer'),
            created_at=data.get('created_at')
        )
