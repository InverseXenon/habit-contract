"""
AI Routes — THIN layer only.

Endpoints:
  POST /api/ai/recommend  — habit suggestion from user goal
  POST /api/ai/risk       — risk analysis for a contract
"""
from flask import Blueprint, request, jsonify

from app.services import ai_service
from app.utils.logger import setup_logger

logger = setup_logger(__name__)
ai_bp = Blueprint("ai", __name__)


@ai_bp.post("/ai/recommend")
def recommend_habit():
    body = request.get_json() or {}
    goal = body.get("goal", "").strip()

    if not goal:
        return jsonify({"error": "Provide a 'goal' field describing what you want to achieve."}), 400

    recommendation = ai_service.get_habit_recommendation(goal)
    return jsonify(recommendation), 200


@ai_bp.post("/ai/risk")
def analyze_risk():
    body = request.get_json() or {}
    contract_data = {
        "title": body.get("title", ""),
        "required_frequency_per_week": body.get("required_frequency_per_week"),
        "start_date": body.get("start_date", ""),
        "end_date": body.get("end_date", ""),
    }

    if not contract_data["title"] or contract_data["required_frequency_per_week"] is None:
        return jsonify({"error": "Provide 'title' and 'required_frequency_per_week'."}), 400

    result = ai_service.analyze_contract_risk(contract_data)
    return jsonify(result), 200
