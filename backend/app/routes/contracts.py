"""
Contract Routes — THIN layer only.

Responsibility: parse HTTP request → call service → return JSON.
Zero business logic here.
"""
from flask import Blueprint, request, jsonify
from pydantic import ValidationError

from app.schemas.contract import ContractCreateSchema, ContractUpdateSchema
from app.services import contract_service
from app.utils.logger import setup_logger

logger = setup_logger(__name__)
contracts_bp = Blueprint("contracts", __name__)


@contracts_bp.post("/contracts")
def create_contract():
    try:
        data = ContractCreateSchema.model_validate(request.get_json())
    except ValidationError as e:
        return jsonify({"error": "Validation failed", "detail": e.errors()}), 400

    contract = contract_service.create_contract(data)
    return jsonify(contract.to_dict()), 201


@contracts_bp.get("/contracts")
def list_contracts():
    contracts = contract_service.list_contracts()
    return jsonify([c.to_dict() for c in contracts]), 200


@contracts_bp.get("/contracts/<int:contract_id>")
def get_contract(contract_id: int):
    contract = contract_service.get_contract(contract_id)
    summary = contract_service.get_contract_summary(contract_id)
    data = contract.to_dict()
    data["summary"] = summary
    return jsonify(data), 200


@contracts_bp.patch("/contracts/<int:contract_id>")
def update_contract(contract_id: int):
    try:
        data = ContractUpdateSchema.model_validate(request.get_json())
    except ValidationError as e:
        return jsonify({"error": "Validation failed", "detail": e.errors()}), 400

    contract = contract_service.update_contract(contract_id, data)
    return jsonify(contract.to_dict()), 200


@contracts_bp.patch("/contracts/<int:contract_id>/activate")
def activate_contract(contract_id: int):
    contract = contract_service.activate_contract(contract_id)
    return jsonify(contract.to_dict()), 200


@contracts_bp.post("/contracts/<int:contract_id>/stripe-session")
def create_stripe_session(contract_id: int):
    """Create a Stripe Checkout Session for the stake."""
    try:
        session = contract_service.get_stripe_session(contract_id)
        if not session:
            return jsonify({"error": "Payment already confirmed or session creation failed"}), 400
        return jsonify({"sessionId": session.id, "url": session.url}), 200
    except Exception as e:
        logger.error(f"Stripe session error: {e}")
        return jsonify({"error": str(e)}), 500


@contracts_bp.get("/contracts/<int:contract_id>/verify-payment")
def verify_stripe_payment(contract_id: int):
    """Verify payment status via session ID."""
    session_id = request.args.get("session_id")
    if not session_id:
        return jsonify({"error": "session_id required"}), 400
    
    contract = contract_service.verify_payment(contract_id, session_id)
    return jsonify(contract.to_dict()), 200


@contracts_bp.patch("/contracts/<int:contract_id>/cancel")
def cancel_contract(contract_id: int):
    contract = contract_service.cancel_contract(contract_id)
    return jsonify(contract.to_dict()), 200


@contracts_bp.delete("/contracts/<int:contract_id>")
def delete_contract(contract_id: int):
    contract = contract_service.get_contract(contract_id)
    from app import db
    db.session.delete(contract)
    db.session.commit()
    return jsonify({"message": f"Contract #{contract_id} deleted."}), 200
