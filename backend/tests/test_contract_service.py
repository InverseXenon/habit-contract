"""
Unit Tests — ContractService

Tests state machine transitions, immutability, and auto-evaluation logic.
"""
import pytest
from datetime import date, timedelta

from app import create_app, db
from app.models.contract import ContractStatus
from app.schemas.contract import ContractCreateSchema
from app.services import contract_service
from app.utils.errors import InvalidStateTransition, ContractImmutableError


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def ctx(app):
    with app.app_context():
        yield


def make_contract(ctx, title="Test Habit", freq=3, days=30):
    """Helper to create a default contract."""
    today = date.today()
    schema = ContractCreateSchema(
        title=title,
        start_date=today,
        end_date=today + timedelta(days=days),
        required_frequency_per_week=freq,
    )
    return contract_service.create_contract(schema)


# ─── Creation ────────────────────────────────────────────────────────────────

def test_contract_created_as_draft(app):
    with app.app_context():
        contract = make_contract(None)
        assert contract.status == ContractStatus.DRAFT


def test_contract_create_stores_all_fields(app):
    with app.app_context():
        today = date.today()
        schema = ContractCreateSchema(
            title="Study Daily",
            description="Read for 20 mins",
            start_date=today,
            end_date=today + timedelta(days=14),
            required_frequency_per_week=5,
        )
        contract = contract_service.create_contract(schema)
        assert contract.title == "Study Daily"
        assert contract.required_frequency_per_week == 5
        assert contract.description == "Read for 20 mins"


# ─── State Transitions ───────────────────────────────────────────────────────

def test_draft_to_active_allowed(app):
    with app.app_context():
        contract = make_contract(None)
        activated = contract_service.activate_contract(contract.id)
        assert activated.status == ContractStatus.ACTIVE


def test_active_to_active_raises(app):
    with app.app_context():
        contract = make_contract(None)
        contract_service.activate_contract(contract.id)
        with pytest.raises(InvalidStateTransition):
            contract_service.activate_contract(contract.id)


def test_draft_to_completed_raises(app):
    with app.app_context():
        contract = make_contract(None)
        with pytest.raises(InvalidStateTransition):
            # Trying to go from DRAFT straight to COMPLETED
            from app.services.contract_service import _assert_transition
            _assert_transition(ContractStatus.DRAFT, ContractStatus.COMPLETED)


def test_cancel_draft_contract(app):
    with app.app_context():
        contract = make_contract(None)
        cancelled = contract_service.cancel_contract(contract.id)
        assert cancelled.status == ContractStatus.CANCELLED


def test_cancel_active_contract(app):
    with app.app_context():
        contract = make_contract(None)
        contract_service.activate_contract(contract.id)
        cancelled = contract_service.cancel_contract(contract.id)
        assert cancelled.status == ContractStatus.CANCELLED


def test_can_not_cancel_completed_contract(app):
    with app.app_context():
        with pytest.raises(InvalidStateTransition):
            from app.services.contract_service import _assert_transition
            _assert_transition(ContractStatus.COMPLETED, ContractStatus.CANCELLED)


# ─── Immutability ─────────────────────────────────────────────────────────────

def test_active_contract_cannot_be_edited(app):
    with app.app_context():
        contract = make_contract(None)
        contract_service.activate_contract(contract.id)
        from app.schemas.contract import ContractUpdateSchema
        update_data = ContractUpdateSchema(title="New Title")
        with pytest.raises(ContractImmutableError):
            contract_service.update_contract(contract.id, update_data)


def test_draft_contract_can_be_edited(app):
    with app.app_context():
        contract = make_contract(None)
        from app.schemas.contract import ContractUpdateSchema
        update_data = ContractUpdateSchema(title="Updated Title")
        updated = contract_service.update_contract(contract.id, update_data)
        assert updated.title == "Updated Title"


# ─── Auto-Evaluation ─────────────────────────────────────────────────────────

def test_evaluate_does_nothing_on_draft(app):
    with app.app_context():
        contract = make_contract(None)
        result = contract_service.evaluate_contract(contract.id)
        assert result.status == ContractStatus.DRAFT


def test_evaluate_marks_failed_when_end_date_passed(app):
    with app.app_context():
        today = date.today()
        schema = ContractCreateSchema(
            title="Past Contract",
            start_date=today - timedelta(days=30),
            end_date=today - timedelta(days=1),  # already ended
            required_frequency_per_week=5,
        )
        contract = contract_service.create_contract(schema)
        # Manually set ACTIVE (bypass normal flow for this test)
        from app.models.contract import HabitContract
        c = db.session.get(HabitContract, contract.id)
        c.status = ContractStatus.ACTIVE
        db.session.commit()

        result = contract_service.evaluate_contract(contract.id)
        assert result.status == ContractStatus.FAILED
