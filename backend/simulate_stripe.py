import stripe
import os
from dotenv import dotenv_values
from pathlib import Path

# Load env exactly like the app
_BASE_DIR = Path(__file__).parent
_ENV_FILE = _BASE_DIR / ".env"
_env = dotenv_values(_ENV_FILE)

def _cfg(key: str, default: str = "") -> str:
    val = _env.get(key)
    if val: return val
    return os.getenv(key, default)

stripe.api_key = _cfg("STRIPE_SECRET_KEY", "")

print(f"Using Stripe Key: {stripe.api_key[:5]}...{stripe.api_key[-4:] if len(stripe.api_key) > 5 else ''}")

try:
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'inr',
                'product_data': {'name': "Test Habit"},
                'unit_amount': 10000, # ₹100
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url="http://localhost:5173/success",
        cancel_url="http://localhost:5173/cancel",
    )
    print(f"SUCCESS! Session ID: {session.id}")
except Exception as e:
    print(f"FAILURE: {e}")
