"""
ContractService — All business logic for Habit Contracts.

Rules enforced here:
1. State transitions are explicit and guarded.
2. ACTIVE contracts cannot be edited.
3. Auto-evaluation of COMPLETED vs FAILED after logs.
"""
import math
from datetime import date
from typing import List, Optional

from app import db
from app.models.contract import HabitContract, ContractStatus
from app.schemas.contract import ContractCreateSchema, ContractUpdateSchema
from app.utils.errors import (
    ContractNotFound,
    InvalidStateTransition,
    ContractImmutableError,
)
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# ─── Allowed state transitions ─────────────────────────────────────────────
ALLOWED_TRANSITIONS = {
    ContractStatus.DRAFT: [ContractStatus.ACTIVE, ContractStatus.CANCELLED],
    ContractStatus.ACTIVE: [ContractStatus.COMPLETED, ContractStatus.FAILED, ContractStatus.CANCELLED],
    ContractStatus.COMPLETED: [],
    ContractStatus.FAILED: [],
    ContractStatus.CANCELLED: [],
}


def _assert_transition(current: ContractStatus, target: ContractStatus) -> None:
    """Raise InvalidStateTransition if the move is not allowed."""
    if target not in ALLOWED_TRANSITIONS.get(current, []):
        raise InvalidStateTransition(current.value, target.value)


def _get_or_404(contract_id: int) -> HabitContract:
    contract = db.session.get(HabitContract, contract_id)
    if not contract:
        raise ContractNotFound(contract_id)
    return contract


# ─── Service Functions ──────────────────────────────────────────────────────

def create_contract(data: ContractCreateSchema) -> HabitContract:
    """Create a new contract in DRAFT status."""
    contract = HabitContract(
        title=data.title,
        description=data.description,
        start_date=data.start_date,
        end_date=data.end_date,
        required_frequency_per_week=data.required_frequency_per_week,
        stake_amount=data.stake_amount or 0,
        status=ContractStatus.DRAFT,
        payment_status="unpaid" if (data.stake_amount or 0) > 0 else "active"
    )
    db.session.add(contract)
    db.session.commit()
    logger.info(f"Contract created: id={contract.id} title='{contract.title}' stake={contract.stake_amount}")
    return contract


def get_contract(contract_id: int) -> HabitContract:
    return _get_or_404(contract_id)


def list_contracts() -> List[HabitContract]:
    return db.session.query(HabitContract).order_by(HabitContract.created_at.desc()).all()


def update_contract(contract_id: int, data: ContractUpdateSchema) -> HabitContract:
    """Update a DRAFT contract. Raises ContractImmutableError if ACTIVE or beyond."""
    contract = _get_or_404(contract_id)

    if contract.status != ContractStatus.DRAFT:
        raise ContractImmutableError()

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(contract, field, value)

    # Re-eval payment status if stake changed
    if contract.stake_amount > 0 and not contract.is_paid:
        contract.payment_status = "unpaid"
    elif contract.stake_amount == 0:
        contract.payment_status = "active"

    db.session.commit()
    logger.info(f"Contract updated: id={contract_id}")
    return contract


def confirm_deposit(contract_id: int) -> HabitContract:
    """Simulate payment confirmation."""
    contract = _get_or_404(contract_id)
    if contract.status != ContractStatus.DRAFT:
        raise InvalidStateTransition(contract.status.value, "PAID")
    
    contract.is_paid = True
    contract.payment_status = "active"
    db.session.commit()
    logger.info(f"Deposit confirmed for contract: id={contract_id}")
    return contract


def activate_contract(contract_id: int) -> HabitContract:
    """Transition contract DRAFT → ACTIVE. Requires payment if stake > 0."""
    contract = _get_or_404(contract_id)
    
    # Requirement: If there's a stake, it must be paid first
    if contract.stake_amount > 0 and not contract.is_paid:
        raise InvalidStateTransition(contract.status.value, "ACTIVE", 
                                   reason="Stake must be paid before activation.")

    _assert_transition(contract.status, ContractStatus.ACTIVE)

    contract.status = ContractStatus.ACTIVE
    db.session.commit()
    logger.info(f"Contract activated: id={contract_id}")
    return contract


def cancel_contract(contract_id: int) -> HabitContract:
    """Cancel a DRAFT or ACTIVE contract."""
    contract = _get_or_404(contract_id)
    _assert_transition(contract.status, ContractStatus.CANCELLED)

    contract.status = ContractStatus.CANCELLED
    db.session.commit()
    logger.info(f"Contract cancelled: id={contract_id}")
    return contract


def evaluate_contract(contract_id: int) -> HabitContract:
    """
    Auto-evaluate: determines if contract is COMPLETED or FAILED.
    Also handles payment state (refunded/forfeited).
    """
    contract = _get_or_404(contract_id)

    if contract.status != ContractStatus.ACTIVE:
        return contract

    total_days = (contract.end_date - contract.start_date).days
    total_weeks = math.ceil(total_days / 7)
    required_logs = total_weeks * contract.required_frequency_per_week
    
    # Filter for approved logs only
    approved_logs = [l for l in contract.logs if l.verification_status == "approved"]
    actual_logs = len(approved_logs)

    if actual_logs >= required_logs:
        contract.status = ContractStatus.COMPLETED
        if contract.stake_amount > 0 and contract.stripe_payment_intent_id:
            from app.services import stripe_service
            try:
                stripe_service.refund_stake(contract.stripe_payment_intent_id)
                contract.payment_status = "refunded"
            except Exception as e:
                logger.error(f"Refund failed for contract {contract_id}: {e}")
                contract.payment_status = "refund_pending"
        elif contract.stake_amount > 0:
            contract.payment_status = "refunded" # Fallback for non-stripe or manual
            
        logger.info(f"Contract COMPLETED: id={contract_id}")
    elif contract.end_date < date.today():
        contract.status = ContractStatus.FAILED
        if contract.stake_amount > 0:
            contract.payment_status = "forfeited"
        logger.info(f"Contract FAILED: id={contract_id}")

    db.session.commit()
    return contract


def get_stripe_session(contract_id: int):
    """Generate or retrieve a Stripe Checkout Session for the contract stake."""
    contract = _get_or_404(contract_id)
    if contract.is_paid:
        return None
    
    from app.services import stripe_service
    session = stripe_service.create_checkout_session(
        contract.id, 
        contract.title, 
        contract.stake_amount
    )
    
    contract.stripe_session_id = session.id
    db.session.commit()
    return session


def verify_payment(contract_id: int, session_id: str):
    """Verify that a Stripe session was paid and update contract status."""
    contract = _get_or_404(contract_id)
    if contract.is_paid:
        return contract

    from app.services import stripe_service
    session = stripe_service.get_session(session_id)
    
    if session.payment_status == "paid":
        contract.is_paid = True
        contract.payment_status = "active"
        contract.stripe_payment_intent_id = session.payment_intent
        db.session.commit()
        logger.info(f"Stripe payment verified for contract {contract_id}")
    
    return contract


def get_contract_summary(contract_id: int) -> dict:
    """Return evaluation metadata for a contract."""
    contract = _get_or_404(contract_id)
    total_days = (contract.end_date - contract.start_date).days
    total_weeks = math.ceil(total_days / 7) if total_days > 0 else 1
    required_logs = total_weeks * contract.required_frequency_per_week
    
    # Only count approved logs for summary statistics
    approved_logs = [l for l in contract.logs if l.verification_status == "approved"]
    actual_logs = len(approved_logs)

    return {
        "total_weeks": total_weeks,
        "required_logs": required_logs,
        "actual_logs": actual_logs,
        "completion_percentage": round((actual_logs / required_logs * 100) if required_logs else 0, 1),
        "days_remaining": max((contract.end_date - date.today()).days, 0),
        "stake_amount": contract.stake_amount,
        "is_paid": contract.is_paid,
        "payment_status": contract.payment_status
    }
