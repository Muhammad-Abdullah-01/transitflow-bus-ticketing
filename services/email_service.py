"""
Email Service - Handles sending emails
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class EmailService:
    """Service to send emails via SMTP"""
    
    # Email configuration
    SENDER_EMAIL = os.getenv('SENDER_EMAIL', 'your_email@gmail.com')
    SENDER_PASSWORD = os.getenv('SENDER_PASSWORD', 'your_app_password')
    SMTP_SERVER = 'smtp.gmail.com'
    SMTP_PORT = 587
    
    @classmethod
    def send_email(cls, to_email, subject, body, is_html=False):
        """
        Send email
        
        Args:
            to_email: Recipient email
            subject: Email subject
            body: Email body
            is_html: Whether body is HTML
        
        Returns:
            Dict with success status
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = cls.SENDER_EMAIL
            msg['To'] = to_email
            
            # Attach body
            mime_type = 'html' if is_html else 'plain'
            msg.attach(MIMEText(body, mime_type))
            
            # Send via SMTP
            with smtplib.SMTP(cls.SMTP_SERVER, cls.SMTP_PORT) as server:
                server.starttls()
                server.login(cls.SENDER_EMAIL, cls.SENDER_PASSWORD)
                server.send_message(msg)
            
            return {'success': True, 'message': 'Email sent successfully'}
        
        except Exception as e:
            print(f"Email sending failed: {e}")
            return {'success': False, 'message': str(e)}
    
    @classmethod
    def send_booking_confirmation(cls, user_email, user_name, booking_ref, origin, destination, date, total):
        """Send booking confirmation email"""
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Booking Confirmation</h2>
                <p>Dear {user_name},</p>
                <p>Your booking has been confirmed!</p>
                
                <h3>Booking Details:</h3>
                <ul>
                    <li><strong>Booking Reference:</strong> {booking_ref}</li>
                    <li><strong>Route:</strong> {origin} → {destination}</li>
                    <li><strong>Date:</strong> {date}</li>
                    <li><strong>Total Amount:</strong> Rs {total}</li>
                </ul>
                
                <p>Please complete payment within 24 hours to confirm your reservation.</p>
                
                <p>Thank you for booking with us!</p>
                <p>Bus Ticketing System</p>
            </body>
        </html>
        """
        
        return cls.send_email(
            user_email,
            f"Booking Confirmation - {booking_ref}",
            html_body,
            is_html=True
        )
    
    @classmethod
    def send_payment_confirmation(cls, user_email, user_name, booking_ref, amount, payment_id):
        """Send payment confirmation email"""
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Payment Confirmation</h2>
                <p>Dear {user_name},</p>
                <p>Your payment has been processed successfully!</p>
                
                <h3>Payment Details:</h3>
                <ul>
                    <li><strong>Booking Reference:</strong> {booking_ref}</li>
                    <li><strong>Amount Paid:</strong> Rs {amount}</li>
                    <li><strong>Payment ID:</strong> {payment_id}</li>
                    <li><strong>Status:</strong> Completed</li>
                </ul>
                
                <p>Your e-ticket has been attached. Please keep it safe for your journey.</p>
                
                <p>Thank you!</p>
                <p>Bus Ticketing System</p>
            </body>
        </html>
        """
        
        return cls.send_email(
            user_email,
            f"Payment Confirmation - {booking_ref}",
            html_body,
            is_html=True
        )
    
    @classmethod
    def send_departure_reminder(cls, user_email, user_name, booking_ref, origin, destination, departure_time):
        """Send departure reminder email"""
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Travel Reminder</h2>
                <p>Dear {user_name},</p>
                <p>This is a reminder about your upcoming journey!</p>
                
                <h3>Trip Details:</h3>
                <ul>
                    <li><strong>Booking Reference:</strong> {booking_ref}</li>
                    <li><strong>Route:</strong> {origin} → {destination}</li>
                    <li><strong>Departure Time:</strong> {departure_time}</li>
                </ul>
                
                <p>Please arrive at the boarding point 15 minutes before departure.</p>
                
                <p>Safe travels!</p>
                <p>Bus Ticketing System</p>
            </body>
        </html>
        """
        
        return cls.send_email(
            user_email,
            f"Travel Reminder - {booking_ref}",
            html_body,
            is_html=True
        )
    
    @classmethod
    def send_password_reset(cls, user_email, user_name, reset_token):
        """Send password reset email"""
        
        reset_link = f"http://yourdomain.com/reset-password?token={reset_token}"
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Password Reset Request</h2>
                <p>Dear {user_name},</p>
                <p>We received a request to reset your password.</p>
                
                <p><a href="{reset_link}" style="background-color: #4A90E2; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Reset Password</a></p>
                
                <p>This link will expire in 24 hours.</p>
                <p>If you didn't request this, please ignore this email.</p>
                
                <p>Bus Ticketing System</p>
            </body>
        </html>
        """
        
        return cls.send_email(
            user_email,
            "Password Reset Request",
            html_body,
            is_html=True
        )
    
    @classmethod
    def send_booking_cancelled_email(cls, user_email, user_name, booking_ref):
        """Send booking cancellation notification email"""
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Booking Cancelled</h2>
                <p>Dear {user_name},</p>
                
                <p>Your booking has been automatically cancelled due to unpaid payment.</p>
                
                <div style="background-color: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p><strong>Booking Reference:</strong> {booking_ref}</p>
                    <p><strong>Reason:</strong> Payment not received within 24 hours</p>
                </div>
                
                <p>Your seat(s) have been released and are now available for other passengers.</p>
                
                <p>To book your journey, please make a new booking and complete the payment immediately.</p>
                
                <p>If you have any questions, please contact our support team.</p>
                
                <p>Bus Ticketing System</p>
            </body>
        </html>
        """
        
        return cls.send_email(
            user_email,
            f"Booking Cancelled - {booking_ref}",
            html_body,
            is_html=True
        )
    
    @classmethod
    def send_departure_reminder(cls, user_email, user_name, booking_ref, origin, destination, departure_time, bus_number):
        """Send departure reminder email"""
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Departure Reminder</h2>
                <p>Dear {user_name},</p>
                
                <p>This is a reminder that your journey is scheduled for tomorrow. Please be on time!</p>
                
                <div style="background-color: #f0f8ff; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p><strong>Booking Reference:</strong> {booking_ref}</p>
                    <p><strong>Route:</strong> {origin} → {destination}</p>
                    <p><strong>Departure Time:</strong> {departure_time}</p>
                    <p><strong>Bus Number:</strong> {bus_number}</p>
                </div>
                
                <p><strong>Important Reminders:</strong></p>
                <ul>
                    <li>Reach the bus terminal 30 minutes before departure</li>
                    <li>Keep your e-ticket or booking reference ready</li>
                    <li>Carry a valid ID proof</li>
                    <li>Contact us immediately if you need to cancel or reschedule</li>
                </ul>
                
                <p>Have a safe and pleasant journey!</p>
                
                <p>Bus Ticketing System</p>
            </body>
        </html>
        """
        
        return cls.send_email(
            user_email,
            f"Departure Reminder - {booking_ref}",
            html_body,
            is_html=True
        )
    
    @classmethod
    def send_schedule_change_alert(cls, user_email, user_name, booking_ref, origin, destination, change_type, old_value, new_value):
        """Send schedule change notification email"""
        
        # Format change message
        if change_type == 'time':
            change_msg = f"<p><strong>Departure Time Changed:</strong> {old_value} → {new_value}</p>"
        elif change_type == 'date':
            change_msg = f"<p><strong>Departure Date Changed:</strong> {old_value} → {new_value}</p>"
        elif change_type == 'bus':
            change_msg = f"<p><strong>Bus Changed:</strong> {old_value} → {new_value}</p>"
        elif change_type == 'cancelled':
            change_msg = f"<p style='color: red;'><strong>⚠️ Schedule Cancelled</strong></p>"
        else:
            change_msg = f"<p><strong>{change_type}:</strong> {old_value} → {new_value}</p>"
        
        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Schedule Change Alert</h2>
                <p>Dear {user_name},</p>
                
                <p>We are notifying you of an important change to your booking:</p>
                
                <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #ff9800;">
                    <p><strong>Booking Reference:</strong> {booking_ref}</p>
                    <p><strong>Route:</strong> {origin} → {destination}</p>
                    {change_msg}
                </div>
                
                <p>Please review your booking and confirm the new details. If you have any concerns or wish to cancel this booking, please contact our support team immediately.</p>
                
                <p><strong>Your Options:</strong></p>
                <ul>
                    <li>Accept the new schedule</li>
                    <li>Cancel the booking (cancellation policy applies)</li>
                    <li>Contact support for assistance</li>
                </ul>
                
                <p>Bus Ticketing System</p>
            </body>
        </html>
        """
        
        return cls.send_email(
            user_email,
            f"Schedule Change Alert - {booking_ref}",
            html_body,
            is_html=True
        )
