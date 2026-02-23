"""
LogService — All business logic for Habit Logs.

Validation rules enforced here:
1. Contract must be ACTIVE.
2. Log date cannot be in the future.
3. Log date must fall within the contract period.
4. No duplicate logs for same day.
"""
from datetime import date
from typing import List

from app import db
from app.models.contract import ContractStatus
from app.models.log import HabitLog
from app.schemas.log import LogCreateSchema
from app.services import contract_service, ai_service
from app.utils.errors import LogValidationError, DuplicateLogError
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


def add_log(contract_id: int, data: LogCreateSchema) -> HabitLog:
    """
    Add a daily habit completion log with full validation.

    Guards:
     - Contract must exist (raises ContractNotFound if not)
     - Contract must be ACTIVE
     - Date may not be in the future
     - Date must be within [start_date, end_date]
     - No duplicate for this contract on same day
    """
    contract = contract_service.get_contract(contract_id)

    # Guard 1: Contract must be ACTIVE
    if contract.status != ContractStatus.ACTIVE:
        raise LogValidationError(
            f"Cannot log for a contract with status '{contract.status.value}'. "
            "Contract must be ACTIVE."
        )

    log_date: date = data.completed_date

    # Guard 2: No future dates
    if log_date > date.today():
        raise LogValidationError(
            f"Future date '{log_date}' is not allowed. You can only log today or past dates."
        )

    # Guard 3: Must be within contract period
    if log_date < contract.start_date or log_date > contract.end_date:
        raise LogValidationError(
            f"Date '{log_date}' is outside the contract period "
            f"({contract.start_date} → {contract.end_date})."
        )

    # Guard 4: No duplicate log
    existing = (
        db.session.query(HabitLog)
        .filter_by(contract_id=contract_id, completed_date=log_date)
        .first()
    )
    if existing:
        raise DuplicateLogError(str(log_date))

    log = HabitLog(
        contract_id=contract_id, 
        completed_date=log_date,
        proof_text=data.proof_text,
        proof_image_url=data.proof_image_url,
        verification_status="pending"
    )
    db.session.add(log)
    db.session.commit()

    logger.info(f"Log added (Pending Verification): contract_id={contract_id}, date={log_date}")

    # TRIGGER AI PRE-CHECK — assessment influences verification status
    try:
        ai_resp = ai_service.validate_proof(contract.title, data.proof_text)
        assessment = ai_resp.get("assessment", "suspicious")
        confidence = ai_resp.get("confidence", 50)
        reason = ai_resp.get("reason", "No details provided.")

        if assessment == "valid" and confidence >= 65:
            # Auto-approve high-confidence valid proofs
            log.verification_status = "approved"
            log.admin_comment = f"✅ Auto-approved by AI ({confidence}% confidence): {reason}"
            logger.info(f"Log {log.id} auto-approved by AI (confidence: {confidence}%)")
            # Trigger contract evaluation since it's now approved
            contract_service.evaluate_contract(contract_id)
        elif assessment == "rejected":
            log.verification_status = "rejected"
            log.admin_comment = f"❌ Rejected by AI ({confidence}% confidence): {reason}"
            logger.info(f"Log {log.id} auto-rejected by AI (confidence: {confidence}%)")
        else:
            # Suspicious or low-confidence — keep pending for admin review
            log.admin_comment = f"⚠️ Flagged for review ({confidence}% confidence): {reason}"
            logger.info(f"Log {log.id} flagged for manual review (assessment: {assessment}, confidence: {confidence}%)")

        db.session.commit()
    except Exception as e:
        logger.warning(f"AI Proof Validation failed: {e}")

    return log


def get_logs(contract_id: int) -> List[HabitLog]:
    """Return all logs for a contract, sorted by date ascending."""
    contract_service.get_contract(contract_id)  # 404 check
    return (
        db.session.query(HabitLog)
        .filter_by(contract_id=contract_id)
        .order_by(HabitLog.completed_date.asc())
        .all()
    )
