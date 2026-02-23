"""
Application Entry Point
"""
import os
from dotenv import load_dotenv

# Load .env BEFORE config reads os.getenv() — order matters
load_dotenv(override=True) # override=True ensures .env always wins, even if var exists as empty

from app import create_app

app = create_app(os.getenv("FLASK_ENV", "development"))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
