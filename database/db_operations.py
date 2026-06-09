import sqlite3
import hashlib
from datetime import datetime, date
import random
import string

# ==================== HELPER FUNCTIONS ====================

def get_schedule_full_info(schedule_id):
    """Get complete schedule information including route and bus details"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                s.*,
                r.origin,
                r.destination,
                r.distance_km,
                b.bus_number,
                b.bus_type,
                b.total_seats
            FROM schedules s
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses b ON s.bus_id = b.bus_id
            WHERE s.schedule_id = ?
        ''', (schedule_id,))
        
        schedule = cursor.fetchone()
        
        if schedule:
            return dict(schedule)
        return None
    
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        if conn:
            conn.close()


def check_seat_availability(schedule_id, seat_numbers):
    """Check if specific seats are available"""
    booked_seats = get_booked_seats(schedule_id)
    
    unavailable = []
    for seat in seat_numbers:
        if seat in booked_seats:
            unavailable.append(seat)
    
    if unavailable:
        return {
            'available': False,
            'unavailable_seats': unavailable,
            'message': f"Seats {', '.join(unavailable)} are already booked"
        }
    else:
        return {
            'available': True,
            'message': 'All seats are available'
        }
def get_cities_list():
    """Get unique list of all cities (origins and destinations)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT origin FROM routes
            UNION
            SELECT DISTINCT destination FROM routes
            ORDER BY origin
        ''')
        
        cities = cursor.fetchall()
        return [city[0] for city in cities]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()
            
def get_connection():
    """Get database connection with proper settings"""
    conn = sqlite3.connect('database.db', timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    conn.execute('PRAGMA journal_mode=WAL')  # Enable Write-Ahead Logging for better concurrency
    return conn

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_booking_ref():
    """Generate unique booking reference"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_part = ''.join(random.choices(string.digits, k=4))
    return f'BUS{timestamp}{random_part}'

# ==================== USER FUNCTIONS ====================

def create_user(name, email, phone, password, role='customer'):
    """Register a new user"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        password_hash = hash_password(password)
        
        cursor.execute('''
            INSERT INTO users (name, email, phone, password_hash, role)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, email, phone, password_hash, role))
        
        user_id = cursor.lastrowid
        conn.commit()
        
        return {'success': True, 'user_id': user_id, 'message': 'User created successfully'}
    
    except sqlite3.IntegrityError:
        return {'success': False, 'message': 'Email already exists'}
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def authenticate_user(email, password):
    """Authenticate user login"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        password_hash = hash_password(password)
        
        cursor.execute('''
            SELECT user_id, name, email, phone, role
            FROM users
            WHERE email = ? AND password_hash = ?
        ''', (email, password_hash))
        
        user = cursor.fetchone()
        
        if user:
            return {
                'success': True,
                'user': {
                    'user_id': user['user_id'],
                    'name': user['name'],
                    'email': user['email'],
                    'phone': user['phone'],
                    'role': user['role']
                }
            }
        else:
            return {'success': False, 'message': 'Invalid email or password'}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def get_user_by_id(user_id):
    """Get user details by ID"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        
        if user:
            return dict(user)
        return None
    
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        if conn:
            conn.close()

def update_user_profile(user_id, name=None, phone=None):
    """Update user profile information"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if name:
            updates.append("name = ?")
            params.append(name)
        
        if phone:
            updates.append("phone = ?")
            params.append(phone)
        
        if not updates:
            return {'success': False, 'message': 'No updates provided'}
        
        params.append(user_id)
        query = f"UPDATE users SET {', '.join(updates)} WHERE user_id = ?"
        
        cursor.execute(query, params)
        conn.commit()
        
        if cursor.rowcount > 0:
            return {'success': True, 'message': 'Profile updated successfully'}
        else:
            return {'success': False, 'message': 'User not found'}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def update_password(user_id, old_password, new_password):
    """Update user password with verification"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Verify old password
        old_hash = hash_password(old_password)
        cursor.execute('SELECT user_id FROM users WHERE user_id = ? AND password_hash = ?', 
                      (user_id, old_hash))
        
        if not cursor.fetchone():
            return {'success': False, 'message': 'Current password is incorrect'}
        
        # Update to new password
        new_hash = hash_password(new_password)
        cursor.execute('UPDATE users SET password_hash = ? WHERE user_id = ?', 
                      (new_hash, user_id))
        
        conn.commit()
        
        return {'success': True, 'message': 'Password updated successfully'}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def reset_password_by_email(email, new_password):
    """Reset password using email (for forgot password feature)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        new_hash = hash_password(new_password)
        
        cursor.execute('UPDATE users SET password_hash = ? WHERE email = ?', 
                      (new_hash, email))
        
        conn.commit()
        
        if cursor.rowcount > 0:
            return {'success': True, 'message': 'Password reset successful'}
        else:
            return {'success': False, 'message': 'Email not found'}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

# ==================== ROUTE FUNCTIONS ====================

def get_all_routes():
    """Get all routes"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM routes ORDER BY origin, destination')
        routes = cursor.fetchall()
        
        return [dict(route) for route in routes]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def add_route(origin, destination, distance_km, base_price):
    """Add new route"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO routes (origin, destination, distance_km, base_price)
            VALUES (?, ?, ?, ?)
        ''', (origin, destination, distance_km, base_price))
        
        route_id = cursor.lastrowid
        conn.commit()
        
        return {'success': True, 'route_id': route_id}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def update_route(route_id, origin=None, destination=None, distance_km=None, base_price=None):
    """Update route details (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if origin:
            updates.append("origin = ?")
            params.append(origin)
        if destination:
            updates.append("destination = ?")
            params.append(destination)
        if distance_km is not None:
            updates.append("distance_km = ?")
            params.append(distance_km)
        if base_price is not None:
            updates.append("base_price = ?")
            params.append(base_price)
        
        if not updates:
            return {'success': False, 'message': 'No updates provided'}
        
        params.append(route_id)
        query = f"UPDATE routes SET {', '.join(updates)} WHERE route_id = ?"
        
        cursor.execute(query, params)
        conn.commit()
        
        return {'success': True, 'message': 'Route updated successfully'}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def delete_route(route_id):
    """Delete a route (admin) - only if no schedules exist"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if route has schedules
        cursor.execute('SELECT COUNT(*) as count FROM schedules WHERE route_id = ?', (route_id,))
        count = cursor.fetchone()['count']
        
        if count > 0:
            return {'success': False, 'message': 'Cannot delete route with existing schedules'}
        
        cursor.execute('DELETE FROM routes WHERE route_id = ?', (route_id,))
        conn.commit()
        
        return {'success': True, 'message': 'Route deleted successfully'}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

# ==================== SCHEDULE FUNCTIONS ====================

def search_schedules(origin='', destination='', date='', departure_time=None, bus_type=None):
    """Search available schedules with optional filters
    
    Args:
        origin: Origin city (optional - if empty, all origins matched)
        destination: Destination city (optional - if empty, all destinations matched)
        date: Departure date YYYY-MM-DD (optional - if empty, all dates matched)
        departure_time: Specific departure time (optional)
        bus_type: Bus class type (optional)
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                s.schedule_id,
                s.departure_date,
                s.departure_time,
                s.arrival_time,
                s.price,
                s.available_seats,
                s.status,
                r.origin,
                r.destination,
                r.distance_km,
                b.bus_number,
                b.bus_type,
                b.total_seats
            FROM schedules s
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses b ON s.bus_id = b.bus_id
            WHERE s.status = 'scheduled' AND s.available_seats > 0
        '''
        
        params = []
        
        # Add origin filter if provided
        if origin and origin.strip():
            query += ' AND UPPER(r.origin) = UPPER(?)'
            params.append(origin.strip())
        
        # Add destination filter if provided
        if destination and destination.strip():
            query += ' AND UPPER(r.destination) = UPPER(?)'
            params.append(destination.strip())
        
        # Add date filter if provided
        if date and date.strip():
            query += ' AND s.departure_date = ?'
            params.append(date.strip())
        
        # Add time filter if provided
        if departure_time and departure_time.strip():
            query += ' AND s.departure_time = ?'
            params.append(departure_time.strip())
        
        # Add bus type filter if provided
        if bus_type and bus_type != 'Any' and bus_type.strip():
            query += ' AND b.bus_type = ?'
            params.append(bus_type.strip())
        
        query += ' ORDER BY s.departure_date, s.departure_time'
        
        cursor.execute(query, params)
        
        schedules = cursor.fetchall()
        
        return [dict(schedule) for schedule in schedules]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_available_bus_types(origin='', destination='', date=''):
    """Get all available bus types for a route (all parameters optional)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT DISTINCT b.bus_type
            FROM schedules s
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses b ON s.bus_id = b.bus_id
            WHERE s.status = 'scheduled' AND s.available_seats > 0
        '''
        
        params = []
        
        # Add filters only if provided
        if origin and origin.strip():
            query += ' AND UPPER(r.origin) = UPPER(?)'
            params.append(origin.strip())
        
        if destination and destination.strip():
            query += ' AND UPPER(r.destination) = UPPER(?)'
            params.append(destination.strip())
        
        if date and date.strip():
            query += ' AND s.departure_date = ?'
            params.append(date.strip())
        
        query += ' ORDER BY b.bus_type'
        
        cursor.execute(query, params)
        
        types = cursor.fetchall()
        return [t['bus_type'] for t in types]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_available_departure_times(origin='', destination='', date=''):
    """Get all available departure times for a route (all parameters optional)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT DISTINCT s.departure_time
            FROM schedules s
            JOIN routes r ON s.route_id = r.route_id
            WHERE s.status = 'scheduled' AND s.available_seats > 0
        '''
        
        params = []
        
        # Add filters only if provided
        if origin and origin.strip():
            query += ' AND UPPER(r.origin) = UPPER(?)'
            params.append(origin.strip())
        
        if destination and destination.strip():
            query += ' AND UPPER(r.destination) = UPPER(?)'
            params.append(destination.strip())
        
        if date and date.strip():
            query += ' AND s.departure_date = ?'
            params.append(date.strip())
        
        query += ' ORDER BY s.departure_time'
        
        cursor.execute(query, params)
        
        times = cursor.fetchall()
        return [t['departure_time'] for t in times]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def get_all_schedules():
    """Get all schedules"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                s.*,
                r.origin,
                r.destination,
                b.bus_number,
                b.bus_type
            FROM schedules s
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses b ON s.bus_id = b.bus_id
            ORDER BY s.departure_date DESC, s.departure_time
        ''')
        
        schedules = cursor.fetchall()
        
        return [dict(schedule) for schedule in schedules]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def add_schedule(route_id, bus_id, departure_date, departure_time, arrival_time, price, available_seats=None):
    """Add new schedule. Admin may optionally provide `available_seats`.

    If `available_seats` is not provided, it defaults to the bus' `total_seats`.
    If provided and greater than bus capacity, it will be clamped to capacity.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Get total seats from bus
        cursor.execute('SELECT total_seats FROM buses WHERE bus_id = ?', (bus_id,))
        bus = cursor.fetchone()

        if not bus:
            return {'success': False, 'message': 'Bus not found'}

        total_seats = bus['total_seats']

        # determine available seats
        if available_seats is None:
            seats_to_use = total_seats
        else:
            try:
                seats_to_use = int(available_seats)
            except Exception:
                seats_to_use = total_seats

            # clamp to capacity
            if seats_to_use > total_seats:
                seats_to_use = total_seats
            if seats_to_use < 0:
                seats_to_use = 0

        cursor.execute('''
            INSERT INTO schedules (route_id, bus_id, departure_date, departure_time, 
                                 arrival_time, price, available_seats)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (route_id, bus_id, departure_date, departure_time, arrival_time, price, seats_to_use))

        schedule_id = cursor.lastrowid
        conn.commit()

        return {'success': True, 'schedule_id': schedule_id}

    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def update_schedule(schedule_id, route_id=None, bus_id=None, departure_date=None, departure_time=None, 
                   arrival_time=None, price=None, available_seats=None, status=None, admin_id=None, change_reason=None):
    """Update schedule details (admin) with change logging.

    Supports updating route_id, bus_id and available_seats in addition to date/time/arrival/price/status.
    When bus_id changes and no available_seats provided, available_seats will be reset to the new bus capacity.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Get current schedule before updating
        cursor.execute('SELECT route_id, bus_id, departure_date, departure_time, arrival_time, price, available_seats, status FROM schedules WHERE schedule_id = ?', (schedule_id,))
        old_schedule = cursor.fetchone()

        if not old_schedule:
            return {'success': False, 'message': 'Schedule not found'}

        updates = []
        params = []
        changes = []

        if route_id is not None and route_id != old_schedule['route_id']:
            updates.append('route_id = ?')
            params.append(route_id)
            changes.append({'type': 'route', 'old': str(old_schedule['route_id']), 'new': str(route_id)})

        if bus_id is not None and bus_id != old_schedule['bus_id']:
            updates.append('bus_id = ?')
            params.append(bus_id)
            changes.append({'type': 'bus', 'old': str(old_schedule['bus_id']), 'new': str(bus_id)})

        if departure_date and departure_date != old_schedule['departure_date']:
            updates.append('departure_date = ?')
            params.append(departure_date)
            changes.append({'type': 'date', 'old': old_schedule['departure_date'], 'new': departure_date})

        if departure_time and departure_time != old_schedule['departure_time']:
            updates.append('departure_time = ?')
            params.append(departure_time)
            changes.append({'type': 'time', 'old': old_schedule['departure_time'], 'new': departure_time})

        if arrival_time and arrival_time != old_schedule['arrival_time']:
            updates.append('arrival_time = ?')
            params.append(arrival_time)
            changes.append({'type': 'arrival_time', 'old': old_schedule['arrival_time'], 'new': arrival_time})

        if price is not None and price != old_schedule['price']:
            updates.append('price = ?')
            params.append(price)
            changes.append({'type': 'price', 'old': str(old_schedule['price']), 'new': str(price)})

        # handle available seats
        if available_seats is not None:
            try:
                seats_val = int(available_seats)
            except Exception:
                seats_val = old_schedule['available_seats']

            # if bus_id is changing, get capacity of new bus
            if bus_id is not None:
                cursor.execute('SELECT total_seats FROM buses WHERE bus_id = ?', (bus_id,))
                new_bus = cursor.fetchone()
                if new_bus:
                    cap = new_bus['total_seats']
                    if seats_val > cap:
                        seats_val = cap
            else:
                # clamp to current bus capacity
                cursor.execute('SELECT total_seats FROM buses WHERE bus_id = ?', (old_schedule['bus_id'],))
                curbus = cursor.fetchone()
                if curbus and seats_val > curbus['total_seats']:
                    seats_val = curbus['total_seats']

            if seats_val != old_schedule['available_seats']:
                updates.append('available_seats = ?')
                params.append(seats_val)
                changes.append({'type': 'available_seats', 'old': str(old_schedule['available_seats']), 'new': str(seats_val)})

        # if bus changed but available_seats not provided, reset available_seats to new bus capacity
        if bus_id is not None and available_seats is None:
            cursor.execute('SELECT total_seats FROM buses WHERE bus_id = ?', (bus_id,))
            new_bus = cursor.fetchone()
            if new_bus:
                cap = new_bus['total_seats']
                if cap != old_schedule['available_seats']:
                    updates.append('available_seats = ?')
                    params.append(cap)
                    changes.append({'type': 'available_seats', 'old': str(old_schedule['available_seats']), 'new': str(cap)})

        if status and status != old_schedule['status']:
            updates.append('status = ?')
            params.append(status)
            changes.append({'type': 'status', 'old': old_schedule['status'], 'new': status})

        if not updates:
            return {'success': False, 'message': 'No changes provided'}

        params.append(schedule_id)
        query = f"UPDATE schedules SET {', '.join(updates)} WHERE schedule_id = ?"

        cursor.execute(query, params)

        # Log each change
        for change in changes:
            log_schedule_change(
                schedule_id,
                change['type'],
                change['old'],
                change['new'],
                admin_id,
                change_reason
            )

        conn.commit()

        return {
            'success': True,
            'message': 'Schedule updated successfully',
            'changes': changes
        }

    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def delete_schedule(schedule_id):
    """Delete a schedule (admin) - only if no bookings exist"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if schedule has bookings
        cursor.execute('''
            SELECT COUNT(*) as count FROM bookings 
            WHERE schedule_id = ? AND booking_status = 'confirmed'
        ''', (schedule_id,))
        count = cursor.fetchone()['count']
        
        if count > 0:
            return {'success': False, 'message': 'Cannot delete schedule with active bookings'}
        
        cursor.execute('DELETE FROM schedules WHERE schedule_id = ?', (schedule_id,))
        conn.commit()
        
        return {'success': True, 'message': 'Schedule deleted successfully'}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def get_booked_seats(schedule_id):
    """Get list of booked seat numbers for a schedule"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT seat_number FROM seats WHERE schedule_id = ?
        ''', (schedule_id,))
        
        seats = cursor.fetchall()
        
        return [seat['seat_number'] for seat in seats]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()

# ==================== BOOKING FUNCTIONS ====================

def create_booking(user_id, schedule_id, seat_numbers, passenger_details, total_amount):
    """Create a new booking"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if seats are available
        booked_seats = get_booked_seats(schedule_id)
        for seat in seat_numbers:
            if seat in booked_seats:
                return {'success': False, 'message': f'Seat {seat} is already booked'}
        
        # Check available seats count
        cursor.execute('SELECT available_seats FROM schedules WHERE schedule_id = ?', (schedule_id,))
        schedule = cursor.fetchone()
        
        if not schedule or schedule['available_seats'] < len(seat_numbers):
            return {'success': False, 'message': 'Not enough seats available'}
        
        # Create booking
        booking_ref = generate_booking_ref()
        
        cursor.execute('''
            INSERT INTO bookings (user_id, schedule_id, booking_ref, num_seats, total_amount)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, schedule_id, booking_ref, len(seat_numbers), total_amount))
        
        booking_id = cursor.lastrowid
        
        # Add seats
        for i, seat_number in enumerate(seat_numbers):
            passenger = passenger_details[i] if i < len(passenger_details) else {}
            cursor.execute('''
                INSERT INTO seats (booking_id, schedule_id, seat_number, passenger_name, passenger_age)
                VALUES (?, ?, ?, ?, ?)
            ''', (booking_id, schedule_id, seat_number, 
                  passenger.get('name', ''), passenger.get('age', None)))
        
        # Update available seats
        cursor.execute('''
            UPDATE schedules 
            SET available_seats = available_seats - ?
            WHERE schedule_id = ?
        ''', (len(seat_numbers), schedule_id))
        
        conn.commit()
        
        return {
            'success': True,
            'booking_id': booking_id,
            'booking_ref': booking_ref,
            'message': 'Booking created successfully'
        }
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def get_user_bookings(user_id):
    """Get all bookings for a user"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                b.*,
                s.departure_date,
                s.departure_time,
                r.origin,
                r.destination,
                bus.bus_number,
                bus.bus_type
            FROM bookings b
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses bus ON s.bus_id = bus.bus_id
            WHERE b.user_id = ?
            ORDER BY b.booking_date DESC
        ''', (user_id,))
        
        bookings = cursor.fetchall()
        
        result = []
        for booking in bookings:
            booking_dict = dict(booking)
            
            # Get seats for this booking
            cursor.execute('''
                SELECT seat_number, passenger_name, passenger_age
                FROM seats
                WHERE booking_id = ?
            ''', (booking_dict['booking_id'],))
            
            seats = cursor.fetchall()
            booking_dict['seats'] = [dict(seat) for seat in seats]
            
            result.append(booking_dict)
        
        return result
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def get_booking_details(booking_id):
    """Get detailed booking information"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                b.*,
                s.departure_date,
                s.departure_time,
                s.arrival_time,
                r.origin,
                r.destination,
                bus.bus_number,
                bus.bus_type
            FROM bookings b
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses bus ON s.bus_id = bus.bus_id
            WHERE b.booking_id = ?
        ''', (booking_id,))
        
        booking = cursor.fetchone()
        
        if not booking:
            return None
        
        booking_dict = dict(booking)
        
        # Get seats
        cursor.execute('''
            SELECT seat_number, passenger_name, passenger_age
            FROM seats
            WHERE booking_id = ?
        ''', (booking_id,))
        
        seats = cursor.fetchall()
        booking_dict['seats'] = [dict(seat) for seat in seats]
        
        return booking_dict
    
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        if conn:
            conn.close()

def cancel_booking(booking_id):
    """Cancel a booking and calculate refund based on cancellation policy"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get booking details with schedule info
        cursor.execute('''
            SELECT 
                b.booking_id,
                b.schedule_id,
                b.num_seats,
                b.booking_status,
                b.total_amount,
                s.departure_date,
                s.departure_time
            FROM bookings b
            JOIN schedules s ON b.schedule_id = s.schedule_id
            WHERE b.booking_id = ?
        ''', (booking_id,))
        
        booking = cursor.fetchone()
        
        if not booking:
            return {'success': False, 'message': 'Booking not found'}
        
        if booking['booking_status'] == 'cancelled':
            return {'success': False, 'message': 'Booking already cancelled'}
        
        # Calculate hours until departure
        from datetime import datetime
        departure_datetime = datetime.strptime(
            f"{booking['departure_date']} {booking['departure_time']}", 
            '%Y-%m-%d %H:%M'
        )
        hours_until_departure = int((departure_datetime - datetime.now()).total_seconds() / 3600)
        
        # Get refund percentage based on policy
        refund_percent = get_refund_percentage(hours_until_departure)
        refund_amount = (booking['total_amount'] * refund_percent) / 100
        
        # Update booking status
        cursor.execute('''
            UPDATE bookings 
            SET booking_status = 'cancelled', payment_status = 'refunded'
            WHERE booking_id = ?
        ''', (booking_id,))
        
        # Return seats to schedule
        cursor.execute('''
            UPDATE schedules 
            SET available_seats = available_seats + ?
            WHERE schedule_id = ?
        ''', (booking['num_seats'], booking['schedule_id']))
        
        # Delete seat records
        cursor.execute('DELETE FROM seats WHERE booking_id = ?', (booking_id,))
        
        conn.commit()
        
        return {
            'success': True,
            'message': 'Booking cancelled successfully',
            'refund_amount': refund_amount,
            'refund_percent': refund_percent,
            'hours_until_departure': hours_until_departure
        }
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def update_payment_status(booking_id, payment_status):
    """Update payment status of a booking"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE bookings 
            SET payment_status = ?
            WHERE booking_id = ?
        ''', (payment_status, booking_id))
        
        conn.commit()
        
        return {'success': True}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

# ==================== BUS FUNCTIONS ====================

def get_all_buses():
    """Get all buses"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM buses ORDER BY bus_number')
        buses = cursor.fetchall()
        
        return [dict(bus) for bus in buses]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def add_bus(bus_number, bus_type, total_seats):
    """Add new bus"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO buses (bus_number, bus_type, total_seats)
            VALUES (?, ?, ?)
        ''', (bus_number, bus_type, total_seats))
        
        bus_id = cursor.lastrowid
        conn.commit()
        
        return {'success': True, 'bus_id': bus_id}
    
    except sqlite3.IntegrityError:
        return {'success': False, 'message': 'Bus number already exists'}
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def update_bus(bus_id, bus_number=None, bus_type=None, total_seats=None, admin_id=None):
    """Update bus information. If `total_seats` changes, adjust associated schedules' available_seats.

    Returns a dict with success flag and list of affected schedules (if seats changed).
    If any schedule has more booked seats than the new capacity, it will set available_seats to 0
    and include that schedule in `overbooked_schedules`.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Fetch current bus
        cursor.execute('SELECT bus_number, bus_type, total_seats FROM buses WHERE bus_id = ?', (bus_id,))
        old_bus = cursor.fetchone()
        if not old_bus:
            return {'success': False, 'message': 'Bus not found'}

        updates = []
        params = []

        if bus_number is not None and bus_number != old_bus['bus_number']:
            updates.append('bus_number = ?')
            params.append(bus_number)

        if bus_type is not None and bus_type != old_bus['bus_type']:
            updates.append('bus_type = ?')
            params.append(bus_type)

        seats_changed = False
        new_total = old_bus['total_seats']
        if total_seats is not None:
            try:
                new_total = int(total_seats)
            except Exception:
                new_total = old_bus['total_seats']

            if new_total != old_bus['total_seats']:
                updates.append('total_seats = ?')
                params.append(new_total)
                seats_changed = True

        if updates:
            params.append(bus_id)
            query = f"UPDATE buses SET {', '.join(updates)} WHERE bus_id = ?"
            cursor.execute(query, params)

        affected = []
        overbooked = []

        # If capacity changed, adjust schedules using this bus
        if seats_changed:
            cursor.execute('SELECT schedule_id, available_seats FROM schedules WHERE bus_id = ?', (bus_id,))
            schedules = cursor.fetchall()
            for s in schedules:
                schedule_id = s['schedule_id']
                # count booked seats for this schedule
                cursor.execute('SELECT COUNT(*) as booked FROM seats WHERE schedule_id = ?', (schedule_id,))
                booked = cursor.fetchone()['booked']

                new_available = new_total - booked
                if new_available < 0:
                    # overbooked: set available to 0 but record
                    new_available = 0
                    overbooked.append(schedule_id)

                if new_available != s['available_seats']:
                    cursor.execute('UPDATE schedules SET available_seats = ? WHERE schedule_id = ?', (new_available, schedule_id))
                    # log change
                    log_schedule_change(schedule_id, 'available_seats', str(s['available_seats']), str(new_available), admin_id, 'Bus capacity changed')
                    affected.append({'schedule_id': schedule_id, 'new_available_seats': new_available, 'booked': booked})

        conn.commit()

        return {'success': True, 'affected_schedules': affected, 'overbooked_schedules': overbooked}

    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def delete_bus(bus_id):
    """Delete a bus if it has no schedules assigned."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) as count FROM schedules WHERE bus_id = ?', (bus_id,))
        count = cursor.fetchone()['count']
        if count > 0:
            return {'success': False, 'message': 'Cannot delete bus with assigned schedules'}

        cursor.execute('DELETE FROM buses WHERE bus_id = ?', (bus_id,))
        conn.commit()
        return {'success': True}

    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

# ==================== DISCOUNT FUNCTIONS ====================

def validate_discount_code(code, amount):
    """Check if discount code is valid and calculate discount"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        today = date.today()
        
        cursor.execute('''
            SELECT * FROM discounts 
            WHERE code = ? AND is_active = 1
            AND valid_from <= ? AND valid_until >= ?
            AND current_uses < max_uses
        ''', (code, today, today))
        
        discount = cursor.fetchone()
        
        if discount:
            discount_amount = amount * (discount['discount_percent'] / 100)
            final_amount = amount - discount_amount
            
            return {
                'success': True,
                'discount_id': discount['discount_id'],
                'code': code,
                'discount_percent': discount['discount_percent'],
                'discount_amount': round(discount_amount, 2),
                'final_amount': round(final_amount, 2)
            }
        else:
            return {'success': False, 'message': 'Invalid or expired discount code'}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def apply_discount_code(discount_id):
    """Increment discount code usage count"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE discounts 
            SET current_uses = current_uses + 1
            WHERE discount_id = ?
        ''', (discount_id,))
        
        conn.commit()
        
        return {'success': True, 'message': 'Discount applied'}
    
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

def get_all_discounts():
    """Get all discount codes (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM discounts ORDER BY valid_until DESC')
        discounts = cursor.fetchall()
        
        return [dict(discount) for discount in discounts]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def add_discount(code, discount_percent, valid_from, valid_until, max_uses):
    """Add new discount code (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO discounts (code, discount_percent, valid_from, valid_until, max_uses)
            VALUES (?, ?, ?, ?, ?)
        ''', (code, discount_percent, valid_from, valid_until, max_uses))
        
        discount_id = cursor.lastrowid
        conn.commit()
        
        return {'success': True, 'discount_id': discount_id}
    
    except sqlite3.IntegrityError:
        return {'success': False, 'message': 'Discount code already exists'}
    except Exception as e:
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()

# ==================== ADMIN/REPORT FUNCTIONS ====================

def get_all_bookings():
    """Get all bookings for admin"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                b.*,
                u.name as user_name,
                u.email as user_email,
                s.departure_date,
                s.departure_time,
                r.origin,
                r.destination,
                bus.bus_number
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses bus ON s.bus_id = bus.bus_id
            ORDER BY b.booking_date DESC
        ''')
        
        bookings = cursor.fetchall()
        
        return [dict(booking) for booking in bookings]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def get_booking_stats():
    """Get booking statistics for admin dashboard"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Total bookings
        cursor.execute("SELECT COUNT(*) as total FROM bookings WHERE booking_status = 'confirmed'")
        total_bookings = cursor.fetchone()['total']
        
        # Total revenue
        cursor.execute('''
            SELECT SUM(total_amount) as revenue 
            FROM bookings 
            WHERE payment_status = 'paid' AND booking_status = 'confirmed'
        ''')
        total_revenue = cursor.fetchone()['revenue'] or 0
        
        # Today's bookings
        cursor.execute('''
            SELECT COUNT(*) as today 
            FROM bookings 
            WHERE DATE(booking_date) = DATE('now') AND booking_status = 'confirmed'
        ''')
        today_bookings = cursor.fetchone()['today']
        
        # Pending payments
        cursor.execute('''
            SELECT COUNT(*) as pending 
            FROM bookings 
            WHERE payment_status = 'pending' AND booking_status = 'confirmed'
        ''')
        pending_payments = cursor.fetchone()['pending']
        
        # Most popular route
        cursor.execute('''
            SELECT r.origin, r.destination, COUNT(*) as count
            FROM bookings b
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            WHERE b.booking_status = 'confirmed'
            GROUP BY r.route_id
            ORDER BY count DESC
            LIMIT 1
        ''')
        popular_route = cursor.fetchone()
        
        return {
            'total_bookings': total_bookings,
            'total_revenue': total_revenue,
            'today_bookings': today_bookings,
            'pending_payments': pending_payments,
            'popular_route': dict(popular_route) if popular_route else None
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {}
    finally:
        if conn:
            conn.close()

def get_revenue_report(start_date=None, end_date=None):
    """Get revenue report for a date range (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        if start_date and end_date:
            cursor.execute('''
                SELECT 
                    DATE(booking_date) as date,
                    COUNT(*) as total_bookings,
                    SUM(total_amount) as revenue,
                    SUM(num_seats) as total_seats
                FROM bookings
                WHERE payment_status = 'paid' 
                AND booking_status = 'confirmed'
                AND DATE(booking_date) BETWEEN ? AND ?
                GROUP BY DATE(booking_date)
                ORDER BY date DESC
            ''', (start_date, end_date))
        else:
            cursor.execute('''
                SELECT 
                    DATE(booking_date) as date,
                    COUNT(*) as total_bookings,
                    SUM(total_amount) as revenue,
                    SUM(num_seats) as total_seats
                FROM bookings
                WHERE payment_status = 'paid' 
                AND booking_status = 'confirmed'
                GROUP BY DATE(booking_date)
                ORDER BY date DESC
                LIMIT 30
            ''')
        
        report = cursor.fetchall()
        return [dict(row) for row in report]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_popular_routes_report():
    """Get most popular routes (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                r.origin,
                r.destination,
                COUNT(*) as total_bookings,
                SUM(b.total_amount) as total_revenue,
                SUM(b.num_seats) as total_passengers
            FROM bookings b
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            WHERE b.booking_status = 'confirmed'
            GROUP BY r.route_id
            ORDER BY total_bookings DESC
            LIMIT 10
        ''')
        
        routes = cursor.fetchall()
        return [dict(route) for route in routes]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


# ==================== SUPPORT TICKETS ====================

def create_support_ticket(user_id, subject, message, category):
    """Create a new support ticket"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO support_tickets (user_id, subject, message, category)
            VALUES (?, ?, ?, ?)
        ''', (user_id, subject, message, category))
        
        conn.commit()
        ticket_id = cursor.lastrowid
        
        return {
            'success': True,
            'message': 'Support ticket created successfully',
            'ticket_id': ticket_id
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()


def get_user_support_tickets(user_id):
    """Get all support tickets for a user"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM support_tickets 
            WHERE user_id = ? 
            ORDER BY created_at DESC
        ''', (user_id,))
        
        tickets = cursor.fetchall()
        return [dict(ticket) for ticket in tickets]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_all_support_tickets():
    """Get all support tickets (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT st.*, u.name, u.email FROM support_tickets st
            JOIN users u ON st.user_id = u.user_id
            ORDER BY st.created_at DESC
        ''')
        
        tickets = cursor.fetchall()
        return [dict(ticket) for ticket in tickets]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_support_ticket_details(ticket_id):
    """Get details of a specific support ticket"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT st.*, u.name, u.email FROM support_tickets st
            JOIN users u ON st.user_id = u.user_id
            WHERE st.ticket_id = ?
        ''', (ticket_id,))
        
        ticket = cursor.fetchone()
        return dict(ticket) if ticket else None
    
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        if conn:
            conn.close()


def respond_to_ticket(ticket_id, response):
    """Admin responds to a support ticket"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE support_tickets 
            SET response = ?, responded_at = CURRENT_TIMESTAMP, status = 'closed'
            WHERE ticket_id = ?
        ''', (response, ticket_id))
        
        conn.commit()
        
        return {
            'success': True,
            'message': 'Response sent successfully'
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()


# ==================== BOOKING MAINTENANCE ====================

def get_pending_bookings_older_than(hours=24):
    """Get bookings with pending payment older than specified hours"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                b.*,
                u.email,
                u.name,
                r.origin,
                r.destination
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            WHERE b.payment_status = 'pending'
            AND b.booking_status = 'confirmed'
            AND datetime(b.booking_date, '+' || ? || ' hours') < datetime('now')
        ''', (hours,))
        
        bookings = cursor.fetchall()
        return [dict(booking) for booking in bookings]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def auto_cancel_unpaid_bookings(hours=24):
    """Automatically cancel bookings with pending payment older than specified hours"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get pending bookings to cancel
        bookings = get_pending_bookings_older_than(hours)
        
        cancelled_count = 0
        for booking in bookings:
            try:
                # Mark booking as cancelled
                cursor.execute('''
                    UPDATE bookings 
                    SET booking_status = 'cancelled'
                    WHERE booking_id = ?
                ''', (booking['booking_id'],))
                
                # Free up seats
                cursor.execute('''
                    DELETE FROM seats WHERE booking_id = ?
                ''', (booking['booking_id'],))
                
                # Increase available seats in schedule
                cursor.execute('''
                    UPDATE schedules 
                    SET available_seats = available_seats + ?
                    WHERE schedule_id = ?
                ''', (booking['num_seats'], booking['schedule_id']))
                
                cancelled_count += 1
            except Exception as e:
                print(f"Error cancelling booking {booking['booking_id']}: {e}")
        
        conn.commit()
        
        return {
            'success': True,
            'cancelled_count': cancelled_count,
            'bookings': bookings
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()


# ==================== CANCELLATION POLICIES ====================

def get_all_cancellation_policies():
    """Get all cancellation policies (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM cancellation_policies
            ORDER BY hours_before_departure DESC
        ''')
        
        policies = cursor.fetchall()
        return [dict(policy) for policy in policies]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_refund_percentage(hours_before_departure):
    """Get refund percentage based on hours before departure"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Find matching policy (highest hours_before_departure that is <= given hours)
        cursor.execute('''
            SELECT refund_percent FROM cancellation_policies
            WHERE hours_before_departure <= ?
            ORDER BY hours_before_departure DESC
            LIMIT 1
        ''', (hours_before_departure,))
        
        result = cursor.fetchone()
        return result['refund_percent'] if result else 0
    
    except Exception as e:
        print(f"Error: {e}")
        return 0
    finally:
        if conn:
            conn.close()


def add_cancellation_policy(hours_before_departure, refund_percent, description):
    """Add a new cancellation policy (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO cancellation_policies (hours_before_departure, refund_percent, description)
            VALUES (?, ?, ?)
        ''', (hours_before_departure, refund_percent, description))
        
        conn.commit()
        
        return {
            'success': True,
            'message': 'Policy added successfully'
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()


def update_cancellation_policy(policy_id, refund_percent, description):
    """Update a cancellation policy (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE cancellation_policies 
            SET refund_percent = ?, description = ?
            WHERE policy_id = ?
        ''', (refund_percent, description, policy_id))
        
        conn.commit()
        
        return {
            'success': True,
            'message': 'Policy updated successfully'
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()


def delete_cancellation_policy(policy_id):
    """Delete a cancellation policy (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM cancellation_policies WHERE policy_id = ?
        ''', (policy_id,))
        
        conn.commit()
        
        return {
            'success': True,
            'message': 'Policy deleted successfully'
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()


# ==================== DEPARTURE REMINDERS ====================

def get_upcoming_departures(hours_ahead=24):
    """Get bookings with departures within specified hours"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                b.booking_id,
                b.booking_ref,
                b.total_amount,
                u.email,
                u.name,
                r.origin,
                r.destination,
                s.departure_date,
                s.departure_time,
                s.bus_id,
                bus.bus_number
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses bus ON s.bus_id = bus.bus_id
            WHERE b.booking_status = 'confirmed'
            AND b.payment_status = 'paid'
            AND datetime(s.departure_date || ' ' || s.departure_time) 
                BETWEEN datetime('now') 
                AND datetime('now', '+' || ? || ' hours')
            AND datetime(s.departure_date || ' ' || s.departure_time) 
                > datetime('now', '-1 hours')
            ORDER BY s.departure_date, s.departure_time
        ''', (hours_ahead,))
        
        bookings = cursor.fetchall()
        return [dict(booking) for booking in bookings]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_departures_within_minutes(minutes_ahead=60):
    """Get bookings with departures within specified minutes (uses minutes instead of hours).

    Returns same structure as `get_upcoming_departures` but allows minute granularity.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT 
                b.booking_id,
                b.booking_ref,
                b.total_amount,
                u.email,
                u.name,
                r.origin,
                r.destination,
                s.departure_date,
                s.departure_time,
                s.bus_id,
                bus.bus_number
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses bus ON s.bus_id = bus.bus_id
            WHERE b.booking_status = 'confirmed'
            AND b.payment_status = 'paid'
            AND datetime(s.departure_date || ' ' || s.departure_time) 
                BETWEEN datetime('now') 
                AND datetime('now', '+' || ? || ' minutes')
            AND datetime(s.departure_date || ' ' || s.departure_time) 
                > datetime('now', '-1 minutes')
            ORDER BY s.departure_date, s.departure_time
        ''', (minutes_ahead,))

        bookings = cursor.fetchall()
        return [dict(booking) for booking in bookings]

    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_bookings_created_between(min_minutes_ago=1, max_minutes_ago=2):
    """Return bookings created between `max_minutes_ago` and `min_minutes_ago`.

    Useful for sending a confirmation ~1 minute after booking creation.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT 
                b.booking_id,
                b.booking_ref,
                b.total_amount,
                b.booking_date,
                u.email,
                u.name,
                r.origin,
                r.destination,
                s.departure_date,
                s.departure_time
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            WHERE b.booking_status = 'confirmed'
              AND b.payment_status = 'paid'
              AND datetime(b.booking_date) BETWEEN datetime('now', '-' || ? || ' minutes') AND datetime('now', '-' || ? || ' minutes')
            ORDER BY b.booking_date DESC
        ''', (str(max_minutes_ago), str(min_minutes_ago)))

        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_bookings_created_between_seconds(min_seconds_ago=60, max_seconds_ago=120):
    """Return bookings created between `max_seconds_ago` and `min_seconds_ago` seconds ago.

    This provides finer control (seconds) so we can send the first confirmation ~60 seconds after booking.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT 
                b.booking_id,
                b.booking_ref,
                b.total_amount,
                b.booking_date,
                u.email,
                u.name,
                r.origin,
                r.destination,
                s.departure_date,
                s.departure_time
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            WHERE b.booking_status = 'confirmed'
              AND b.payment_status = 'paid'
              AND datetime(b.booking_date) BETWEEN datetime('now', '-' || ? || ' seconds') AND datetime('now', '-' || ? || ' seconds')
            ORDER BY b.booking_date DESC
        ''', (str(max_seconds_ago), str(min_seconds_ago)))

        rows = cursor.fetchall()
        return [dict(r) for r in rows]

    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_user_notifications(user_id, hours_ahead=24, days_changes=7):
    """Get notifications for a specific user.

    Returns a list of notifications including:
      - departure reminders for upcoming journeys within `hours_ahead` hours
      - recent schedule_changes affecting the user's bookings within `days_changes` days

    Each notification is a dict with keys: `type` ('reminder'|'change'), `created_at`, and details.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        notifications = []

        # Departure reminders for the user's confirmed & paid bookings
        # Shows all upcoming departures (today onwards)
        cursor.execute('''
            SELECT 
                b.booking_id,
                b.booking_ref,
                s.schedule_id,
                s.departure_date,
                s.departure_time,
                r.origin,
                r.destination,
                s.bus_id,
                bus.bus_number
            FROM bookings b
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses bus ON s.bus_id = bus.bus_id
            WHERE b.user_id = ?
              AND b.booking_status = 'confirmed'
              AND b.payment_status = 'paid'
              AND datetime(s.departure_date || ' ' || s.departure_time) >= datetime('now')
            ORDER BY s.departure_date, s.departure_time
        ''', (user_id,))

        rems = cursor.fetchall()
        for r in rems:
            notifications.append({
                'type': 'reminder',
                'booking_id': r['booking_id'],
                'booking_ref': r['booking_ref'],
                'schedule_id': r['schedule_id'],
                'departure_date': r['departure_date'],
                'departure_time': r['departure_time'],
                'origin': r['origin'],
                'destination': r['destination'],
                'bus_number': r['bus_number'],
                'created_at': r['departure_date'] + ' ' + r['departure_time']
            })

        # Recent schedule changes affecting this user's bookings
        cursor.execute('''
            SELECT sc.*, s.departure_date, s.departure_time, r.origin, r.destination, b.booking_ref
            FROM schedule_changes sc
            JOIN schedules s ON sc.schedule_id = s.schedule_id
            JOIN bookings b ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            WHERE b.user_id = ?
              AND sc.created_at >= datetime('now', '-' || ? || ' days')
            ORDER BY sc.created_at DESC
        ''', (user_id, days_changes))

        changes = cursor.fetchall()
        for c in changes:
            notifications.append({
                'type': 'change',
                'change_id': c['change_id'],
                'schedule_id': c['schedule_id'],
                'change_type': c['change_type'],
                'old_value': c['old_value'],
                'new_value': c['new_value'],
                'change_reason': c['change_reason'],
                'booking_ref': c['booking_ref'],
                'origin': c['origin'],
                'destination': c['destination'],
                'created_at': c['created_at']
            })

        # sort notifications by created_at or departure datetime (newest first)
        def _sort_key(n):
            return n.get('created_at') or ''

        notifications.sort(key=_sort_key, reverse=False)

        return notifications

    except Exception as e:
        print(f"Error getting user notifications: {e}")
        return []
    finally:
        if conn:
            conn.close()


# ==================== SCHEDULE CHANGES ====================

def log_schedule_change(schedule_id, change_type, old_value, new_value, changed_by=None, change_reason=None):
    """Log a schedule change for notification purposes"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO schedule_changes (schedule_id, change_type, old_value, new_value, changed_by, change_reason)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (schedule_id, change_type, old_value, new_value, changed_by, change_reason))
        
        conn.commit()
        return True
    
    except Exception as e:
        print(f"Error logging schedule change: {e}")
        return False
    finally:
        if conn:
            conn.close()


def get_affected_bookings_for_schedule(schedule_id):
    """Get all bookings affected by a schedule change"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                b.booking_id,
                b.booking_ref,
                u.email,
                u.name,
                r.origin,
                r.destination,
                s.departure_date,
                s.departure_time,
                s.bus_id,
                bus.bus_number
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN schedules s ON b.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            JOIN buses bus ON s.bus_id = bus.bus_id
            WHERE b.schedule_id = ?
            AND b.booking_status = 'confirmed'
        ''', (schedule_id,))
        
        bookings = cursor.fetchall()
        return [dict(booking) for booking in bookings]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_recent_schedule_changes(limit=10):
    """Get recent schedule changes (admin)"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                sc.*,
                s.departure_date,
                s.departure_time,
                r.origin,
                r.destination,
                u.name as changed_by_name
            FROM schedule_changes sc
            JOIN schedules s ON sc.schedule_id = s.schedule_id
            JOIN routes r ON s.route_id = r.route_id
            LEFT JOIN users u ON sc.changed_by = u.user_id
            ORDER BY sc.created_at DESC
            LIMIT ?
        ''', (limit,))
        
        changes = cursor.fetchall()
        return [dict(change) for change in changes]
    
    except Exception as e:
        print(f"Error: {e}")
        return []
    finally:
        if conn:
            conn.close()


# ==================== PASSWORD RESET ====================

def create_password_reset_token(email, token_string, expiry_hours=24):
    """Create a password reset token for a user"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get user by email
        cursor.execute('SELECT user_id FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        
        if not user:
            return {'success': False, 'message': 'User not found'}
        
        # Calculate expiry time
        from datetime import datetime, timedelta
        expires_at = datetime.now() + timedelta(hours=expiry_hours)
        
        cursor.execute('''
            INSERT INTO password_reset_tokens (user_id, token, expires_at)
            VALUES (?, ?, ?)
        ''', (user['user_id'], token_string, expires_at.isoformat()))
        
        conn.commit()
        
        return {
            'success': True,
            'message': 'Reset token created',
            'user_id': user['user_id']
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()


def verify_reset_token(token_string):
    """Verify a password reset token"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        from datetime import datetime
        
        cursor.execute('''
            SELECT prt.*, u.email, u.name FROM password_reset_tokens prt
            JOIN users u ON prt.user_id = u.user_id
            WHERE prt.token = ? AND prt.used = 0
        ''', (token_string,))
        
        token_record = cursor.fetchone()
        
        if not token_record:
            return {'success': False, 'message': 'Invalid token'}
        
        # Check if token has expired
        expires_at = datetime.fromisoformat(token_record['expires_at'])
        if datetime.now() > expires_at:
            return {'success': False, 'message': 'Token has expired'}
        
        return {
            'success': True,
            'user_id': token_record['user_id'],
            'email': token_record['email'],
            'name': token_record['name'],
            'token_id': token_record['token_id']
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()


def reset_password_with_token(token_string, new_password):
    """Reset password using a valid token"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Verify token first
        token_result = verify_reset_token(token_string)
        if not token_result.get('success'):
            return token_result
        
        user_id = token_result['user_id']
        token_id = token_result['token_id']
        
        # Hash new password
        password_hash = hashlib.sha256(new_password.encode()).hexdigest()
        
        # Update user password
        cursor.execute('''
            UPDATE users SET password_hash = ? WHERE user_id = ?
        ''', (password_hash, user_id))
        
        # Mark token as used
        cursor.execute('''
            UPDATE password_reset_tokens SET used = 1 WHERE token_id = ?
        ''', (token_id,))
        
        conn.commit()
        
        return {
            'success': True,
            'message': 'Password reset successfully'
        }
    
    except Exception as e:
        print(f"Error: {e}")
        return {'success': False, 'message': str(e)}
    finally:
        if conn:
            conn.close()


def cleanup_expired_tokens():
    """Clean up expired password reset tokens"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        from datetime import datetime
        
        cursor.execute('''
            DELETE FROM password_reset_tokens 
            WHERE expires_at < datetime('now')
        ''')
        
        conn.commit()
        return True
    
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        if conn:
            conn.close()


def get_user_by_email(email):
    """Get user details by email"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        
        return dict(user) if user else None
    
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        if conn:
            conn.close()