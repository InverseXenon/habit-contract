"""
Application Configuration
"""
import os
from pathlib import Path
from dotenv import dotenv_values

# Use Absolute Path for reliability
_BASE_DIR = Path(__file__).parent.parent
_ENV_FILE = _BASE_DIR / ".env"
_env = dotenv_values(_ENV_FILE)

def _cfg(key: str, default: str = "") -> str:
    """Read from .env file directly, then os.environ, then default."""
    val = _env.get(key)
    if val:
        return val
    return os.getenv(key, default)

class DevelopmentConfig:
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = _cfg("DATABASE_URL", "sqlite:///habit_contracts.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    GEMINI_API_KEY = _cfg("GEMINI_API_KEY", "")
    OPENAI_API_KEY = _cfg("OPENAI_API_KEY", "")
    GROQ_API_KEY = _cfg("GROQ_API_KEY", "")
    STRIPE_SECRET_KEY = _cfg("STRIPE_SECRET_KEY", "")
    STRIPE_PUBLIC_KEY = _cfg("STRIPE_PUBLIC_KEY", "")
    STRIPE_WEBHOOK_SECRET = _cfg("STRIPE_WEBHOOK_SECRET", "")
    # Mock mode only if ALL keys are missing
    AI_MOCK_MODE = not (bool(GEMINI_API_KEY) or bool(OPENAI_API_KEY) or bool(GROQ_API_KEY))

class ProductionConfig:
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = _cfg("DATABASE_URL", "")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    GEMINI_API_KEY = _cfg("GEMINI_API_KEY", "")
    OPENAI_API_KEY = _cfg("OPENAI_API_KEY", "")
    GROQ_API_KEY = _cfg("GROQ_API_KEY", "")
    STRIPE_SECRET_KEY = _cfg("STRIPE_SECRET_KEY", "")
    STRIPE_PUBLIC_KEY = _cfg("STRIPE_PUBLIC_KEY", "")
    STRIPE_WEBHOOK_SECRET = _cfg("STRIPE_WEBHOOK_SECRET", "")
    AI_MOCK_MODE = not (bool(GEMINI_API_KEY) or bool(OPENAI_API_KEY) or bool(GROQ_API_KEY))


class TestingConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    GEMINI_API_KEY = ""
    AI_MOCK_MODE = True


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
