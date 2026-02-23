"""
Admin Routes — Endpoints for the developer dashboard.
"""
from flask import Blueprint, jsonify, request
from app.services import admin_service
from app.utils.logger import setup_logger

logger = setup_logger(__name__)
admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/pending-logs", methods=["GET"])
def get_pending_logs():
    """List all logs awaiting verification."""
    logs = admin_service.list_pending_logs()
    return jsonify([l.to_dict() for l in logs]), 200

@admin_bp.route("/logs/<int:log_id>/verify", methods=["POST"])
def verify_log(log_id):
    """Approve or reject a proof submission."""
    data = request.json
    status = data.get("status")
    comment = data.get("comment", "")
    
    try:
        log = admin_service.verify_log(log_id, status, comment)
        if not log:
            return jsonify({"error": "Log not found"}), 404
        return jsonify(log.to_dict()), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@admin_bp.route("/stats", methods=["GET"])
def get_stats():
    """Summary stats for the admin dashboard."""
    stats = admin_service.get_stats()
    return jsonify(stats), 200
