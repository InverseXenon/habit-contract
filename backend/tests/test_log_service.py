"""
Unit Tests — LogService

Tests all 4 validation guards on log submission.
"""
import pytest
from datetime import date, timedelta

from app import create_app, db
from app.models.contract import ContractStatus, HabitContract
from app.schemas.contract import ContractCreateSchema
from app.schemas.log import LogCreateSchema
from app.services import contract_service, log_service
from app.utils.errors import LogValidationError, DuplicateLogError


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


def make_active_contract(app, days=30, freq=3):
    """Create and activate a contract spanning today → today+days."""
    today = date.today()
    schema = ContractCreateSchema(
        title="Active Habit",
        start_date=today,
        end_date=today + timedelta(days=days),
        required_frequency_per_week=freq,
    )
    contract = contract_service.create_contract(schema)
    contract_service.activate_contract(contract.id)
    return contract


# ─── Guard 1: Contract must be ACTIVE ────────────────────────────────────────

def test_log_rejected_for_draft_contract(app):
    with app.app_context():
        today = date.today()
        schema = ContractCreateSchema(
            title="Draft Habit",
            start_date=today,
            end_date=today + timedelta(days=10),
            required_frequency_per_week=3,
        )
        contract = contract_service.create_contract(schema)
        log_data = LogCreateSchema(completed_date=today)
        with pytest.raises(LogValidationError, match="must be ACTIVE"):
            log_service.add_log(contract.id, log_data)


def test_log_rejected_for_cancelled_contract(app):
    with app.app_context():
        today = date.today()
        schema = ContractCreateSchema(
            title="Cancelled Habit",
            start_date=today,
            end_date=today + timedelta(days=10),
            required_frequency_per_week=3,
        )
        contract = contract_service.create_contract(schema)
        contract_service.cancel_contract(contract.id)
        with pytest.raises(LogValidationError, match="must be ACTIVE"):
            log_service.add_log(contract.id, LogCreateSchema(completed_date=today))


# ─── Guard 2: No future dates ────────────────────────────────────────────────

def test_log_rejected_for_future_date(app):
    with app.app_context():
        contract = make_active_contract(app)
        future_date = date.today() + timedelta(days=1)
        with pytest.raises(LogValidationError, match="Future date"):
            log_service.add_log(contract.id, LogCreateSchema(completed_date=future_date))


# ─── Guard 3: Must be within contract period ─────────────────────────────────

def test_log_rejected_outside_contract_period(app):
    with app.app_context():
        today = date.today()
        schema = ContractCreateSchema(
            title="Future Habit",
            start_date=today + timedelta(days=5),  # starts in future
            end_date=today + timedelta(days=35),
            required_frequency_per_week=3,
        )
        contract = contract_service.create_contract(schema)
        # Manually set ACTIVE
        c = db.session.get(HabitContract, contract.id)
        c.status = ContractStatus.ACTIVE
        db.session.commit()

        with pytest.raises(LogValidationError, match="outside the contract period"):
            log_service.add_log(contract.id, LogCreateSchema(completed_date=today))


# ─── Guard 4: No duplicate logs ──────────────────────────────────────────────

def test_duplicate_log_rejected(app):
    with app.app_context():
        contract = make_active_contract(app)
        today = date.today()
        log_service.add_log(contract.id, LogCreateSchema(completed_date=today))
        with pytest.raises(DuplicateLogError):
            log_service.add_log(contract.id, LogCreateSchema(completed_date=today))


# ─── Happy path ───────────────────────────────────────────────────────────────

def test_valid_log_is_accepted(app):
    with app.app_context():
        contract = make_active_contract(app)
        log = log_service.add_log(
            contract.id,
            LogCreateSchema(completed_date=date.today()),
        )
        assert log.contract_id == contract.id
        assert log.completed_date == date.today()
