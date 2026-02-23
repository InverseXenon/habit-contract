"""
Custom Application Exceptions

Each error carries:
- A human-readable message
- An HTTP status code
- Optional extra detail

This keeps error handling consistent across the entire app.
"""
from flask import Flask, jsonify


class AppError(Exception):
    """Base class for all application errors."""
    status_code: int = 500

    def __init__(self, message: str, detail: str = ""):
        super().__init__(message)
        self.message = message
        self.detail = detail

    def to_dict(self) -> dict:
        payload = {"error": self.message}
        if self.detail:
            payload["detail"] = self.detail
        return payload


class ContractNotFound(AppError):
    status_code = 404

    def __init__(self, contract_id: int):
        super().__init__(f"Contract #{contract_id} not found.")


class InvalidStateTransition(AppError):
    status_code = 400

    def __init__(self, current: str, target: str):
        super().__init__(
            f"Cannot transition from {current} to {target}.",
            detail="Check the allowed state transitions: DRAFT→ACTIVE→COMPLETED|FAILED|CANCELLED",
        )


class ContractImmutableError(AppError):
    status_code = 400

    def __init__(self):
        super().__init__(
            "Contract cannot be edited after activation.",
            detail="Only DRAFT contracts are editable.",
        )


class LogValidationError(AppError):
    status_code = 400


class DuplicateLogError(AppError):
    status_code = 409

    def __init__(self, date_str: str):
        super().__init__(
            f"A log for {date_str} already exists.",
            detail="Only one completion per day is allowed.",
        )


class AIServiceError(AppError):
    status_code = 502

    def __init__(self, reason: str = "AI service unavailable."):
        super().__init__(reason)


def register_error_handlers(app: Flask) -> None:
    """Register global error handlers on the Flask app."""

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(404)
    def handle_404(error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(405)
    def handle_405(error):
        return jsonify({"error": "Method not allowed."}), 405

    @app.errorhandler(500)
    def handle_500(error):
        return jsonify({"error": "Internal server error."}), 500
