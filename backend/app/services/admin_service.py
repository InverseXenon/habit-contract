"""
AdminService — Management logic for the developer/admin.
"""
from typing import List
from app import db
from app.models.log import HabitLog
from app.services import contract_service
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

def list_pending_logs() -> List[HabitLog]:
    """Get all logs awaiting verification."""
    return db.session.query(HabitLog).filter_by(verification_status="pending").all()

def verify_log(log_id: int, status: str, comment: str = None) -> HabitLog:
    """Approve or reject a log entry. Trigger contract re-evaluation on approval."""
    log = db.session.get(HabitLog, log_id)
    if not log:
        return None
    
    if status not in ["approved", "rejected"]:
        raise ValueError("Invalid verification status.")

    log.verification_status = status
    log.admin_comment = comment
    db.session.commit()

    logger.info(f"Log {log_id} verified: {status}")

    # If approved, trigger contract evaluation (maybe it's the last log!)
    if status == "approved":
        contract_service.evaluate_contract(log.contract_id)

    return log

def get_stats() -> dict:
    """Global stats for the admin dashboard."""
    total_logs = db.session.query(HabitLog).count()
    pending_logs = db.session.query(HabitLog).filter_by(verification_status="pending").count()
    approved_logs = db.session.query(HabitLog).filter_by(verification_status="approved").count()
    
    return {
        "total_logs": total_logs,
        "pending_logs": pending_logs,
        "approved_logs": approved_logs,
    }
