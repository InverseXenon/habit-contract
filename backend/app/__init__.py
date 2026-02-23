"""
Flask Application Factory
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()


def create_app(config_name: str = "development") -> Flask:
    app = Flask(__name__)

    # Load config
    from app.config import config_map
    app.config.from_object(config_map[config_name])

    # Extensions — permissive CORS for local dev
    db.init_app(app)
    CORS(app) # Simplify to most permissive to debug

    @app.before_request
    def log_request():
        from flask import request
        app.logger.info(f"REQ: {request.method} {request.path} | Origin: {request.headers.get('Origin')}")

    # Startup diagnostic
    from app.utils.logger import setup_logger
    startup_log = setup_logger("startup")
    key_set = bool(app.config.get("GEMINI_API_KEY", ""))
    mode = "🟢 LIVE (Gemini API)" if key_set else "🟡 MOCK MODE — check .env"
    startup_log.info(f"AI mode: {mode}")

    # Register blueprints
    from app.routes.contracts import contracts_bp
    from app.routes.logs import logs_bp
    from app.routes.ai import ai_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(contracts_bp, url_prefix="/api")
    app.register_blueprint(logs_bp, url_prefix="/api")
    app.register_blueprint(ai_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")

    # Register error handlers
    from app.utils.errors import register_error_handlers
    register_error_handlers(app)

    # Create tables
    with app.app_context():
        db.create_all()

    return app
