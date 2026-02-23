"""
Log Routes — THIN layer only.

Responsibility: parse HTTP request → call service → return JSON.
Zero business logic here.
"""
from flask import Blueprint, request, jsonify
from pydantic import ValidationError

from app.schemas.log import LogCreateSchema
from app.services import log_service
from app.utils.logger import setup_logger

logger = setup_logger(__name__)
logs_bp = Blueprint("logs", __name__)


@logs_bp.post("/contracts/<int:contract_id>/logs")
def add_log(contract_id: int):
    try:
        data = LogCreateSchema.model_validate(request.get_json())
    except ValidationError as e:
        return jsonify({"error": "Validation failed", "detail": e.errors()}), 400

    log = log_service.add_log(contract_id, data)
    return jsonify(log.to_dict()), 201


@logs_bp.get("/contracts/<int:contract_id>/logs")
def list_logs(contract_id: int):
    logs = log_service.get_logs(contract_id)
    return jsonify([l.to_dict() for l in logs]), 200
