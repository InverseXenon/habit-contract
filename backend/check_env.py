from dotenv import dotenv_values
from pathlib import Path
import os

_BASE_DIR = Path(__file__).parent
_ENV_FILE = _BASE_DIR / ".env"
_env = dotenv_values(_ENV_FILE)

print(f"Base Dir: {_BASE_DIR}")
print(f"Env File Path: {_ENV_FILE}")
print(f"Env File Exists: {_ENV_FILE.exists()}")
print(f"Loaded Keys from file: {list(_env.keys())}")
print(f"Stripe Secret Key in OS: {'SET' if os.environ.get('STRIPE_SECRET_KEY') else 'NOT SET'}")
print(f"Stripe Public Key in OS: {'SET' if os.environ.get('STRIPE_PUBLIC_KEY') else 'NOT SET'}")
