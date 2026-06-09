"""
Payment Service - Handles payment processing and integration
"""

import os


class PaymentService:
    """Service to handle payment processing"""
    
    # Initialize with your Stripe API key from environment
    STRIPE_KEY = os.getenv('STRIPE_API_KEY', 'sk_test_your_key_here')
    
    def __init__(self, api_key=None):
        """Initialize payment service"""
        self.api_key = api_key or self.STRIPE_KEY
        self._stripe = None
        self._init_stripe()
    
    def _init_stripe(self):
        """Initialize Stripe library if available"""
        try:
            import stripe
            stripe.api_key = self.api_key
            self._stripe = stripe
        except ImportError:
            print("Warning: stripe library not installed. Install with: pip install stripe")
            self._stripe = None
    
    def create_payment_intent(self, amount, booking_ref, customer_email=None, description=None):
        """
        Create a Stripe payment intent for booking
        
        Args:
            amount: Amount in rupees (will be converted to paisa)
            booking_ref: Booking reference number
            customer_email: Customer email
            description: Payment description
        
        Returns:
            Dict with payment intent details or error
        """
        if not self._stripe:
            return {
                'success': False,
                'message': 'Payment service not available. Install stripe: pip install stripe'
            }
        
        try:
            # Convert rupees to paisa (smallest unit)
            amount_paisa = int(amount * 100)
            
            intent = self._stripe.PaymentIntent.create(
                amount=amount_paisa,
                currency='inr',
                metadata={
                    'booking_ref': booking_ref,
                    'customer_email': customer_email
                },
                description=description
            )
            
            return {
                'success': True,
                'payment_intent_id': intent['id'],
                'client_secret': intent['client_secret'],
                'amount': amount,
                'status': intent['status']
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': str(e)
            }
    
    def retrieve_payment_intent(self, payment_intent_id):
        """Retrieve payment intent status"""
        if not self._stripe:
            return {'success': False, 'message': 'Payment service not available'}
        
        try:
            intent = self._stripe.PaymentIntent.retrieve(payment_intent_id)
            return {
                'success': True,
                'status': intent['status'],
                'amount': intent['amount'] / 100,  # Convert from paisa
                'payment_method': intent.get('payment_method')
            }
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    def confirm_payment(self, payment_intent_id):
        """Confirm a payment (for testing/demo)"""
        result = self.retrieve_payment_intent(payment_intent_id)
        
        if result.get('success'):
            status = result.get('status')
            if status == 'succeeded':
                return {'success': True, 'message': 'Payment successful', 'status': status}
            elif status == 'processing':
                return {'success': True, 'message': 'Payment processing', 'status': status}
            else:
                return {'success': False, 'message': f'Payment {status}', 'status': status}
        
        return result
    
    def create_mock_payment(self, amount, booking_ref):
        """
        Create a mock payment for testing (when Stripe not available)
        
        Returns:
            Dict with mock payment details
        """
        return {
            'success': True,
            'payment_id': f'mock_{booking_ref}_{int(amount*100)}',
            'amount': amount,
            'status': 'succeeded',
            'message': 'Mock payment successful'
        }
    
    def validate_card_details(self, card_number, exp_month, exp_year, cvc):
        """Validate card details format (basic validation)"""
        errors = []
        
        # Check card number length
        if not card_number or len(card_number.replace(' ', '')) < 13:
            errors.append('Invalid card number')
        
        # Check expiry
        try:
            exp_month = int(exp_month)
            exp_year = int(exp_year)
            if not (1 <= exp_month <= 12):
                errors.append('Invalid expiry month')
            if exp_year < 25:  # Assuming current year 2025
                errors.append('Card expired')
        except ValueError:
            errors.append('Invalid expiry date')
        
        # Check CVC
        if not cvc or len(cvc) < 3:
            errors.append('Invalid CVC')
        
        return {'valid': len(errors) == 0, 'errors': errors}
