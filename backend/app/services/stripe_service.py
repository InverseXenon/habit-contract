"""
StripeService — Integration with Stripe API for payments and refunds.
"""
import stripe
from flask import current_app, url_for
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

def _get_api_key():
    return current_app.config.get("STRIPE_SECRET_KEY")

def create_checkout_session(contract_id: int, title: str, amount_inr: int) -> stripe.checkout.Session:
    """Create a Stripe Checkout session for a habit stake."""
    api_key = _get_api_key()
    if not api_key:
        raise ValueError("STRIPE_SECRET_KEY is missing from .env backend config")
        
    stripe.api_key = api_key
    
    # Stripe expects amount in subunit (paise for INR)
    unit_amount = amount_inr * 100
    
    # Frontend URLs
    base_url = "http://localhost:5173" 
    
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            billing_address_collection='required',
            line_items=[{
                'price_data': {
                    'currency': 'inr',
                    'product_data': {
                        'name': f"Habit Stake: {title}",
                        'description': f"Locked stake for habit plan #{contract_id}. Refunded on success.",
                    },
                    'unit_amount': unit_amount,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=f"{base_url}/contracts/{contract_id}?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{base_url}/contracts/{contract_id}",
            metadata={
                "contract_id": contract_id
            }
        )
        logger.info(f"Stripe session created: id={session.id} for contract={contract_id}")
        return session
    except stripe.error.StripeError as e:
        logger.error(f"Stripe API error: {e}")
        raise ValueError(f"Stripe Error: {e.user_message or str(e)}")

def get_session(session_id: str) -> stripe.checkout.Session:
    """Retrieve a checkout session to check payment status."""
    api_key = _get_api_key()
    if not api_key:
        raise ValueError("STRIPE_SECRET_KEY missing")
    stripe.api_key = api_key
    return stripe.checkout.Session.retrieve(session_id)

def refund_stake(payment_intent_id: str) -> stripe.Refund:
    """Refund the stake amount to the user."""
    stripe.api_key = _get_api_key()
    refund = stripe.Refund.create(payment_intent=payment_intent_id)
    logger.info(f"Refund initiated for PI: {payment_intent_id}")
    return refund
