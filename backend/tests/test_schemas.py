"""
Unit Tests — Pydantic Schemas

Tests input validation rules before data hits the service layer.
"""
import pytest
from datetime import date, timedelta
from pydantic import ValidationError

from app.schemas.contract import ContractCreateSchema, ContractUpdateSchema
from app.schemas.log import LogCreateSchema


# ─── ContractCreateSchema ────────────────────────────────────────────────────

def test_valid_contract_schema_passes():
    today = date.today()
    schema = ContractCreateSchema(
        title="Morning Run",
        start_date=today,
        end_date=today + timedelta(days=30),
        required_frequency_per_week=4,
    )
    assert schema.title == "Morning Run"


def test_end_date_before_start_date_fails():
    today = date.today()
    with pytest.raises(ValidationError, match="end_date must be after start_date"):
        ContractCreateSchema(
            title="Bad Dates",
            start_date=today,
            end_date=today - timedelta(days=1),
            required_frequency_per_week=3,
        )


def test_equal_start_end_date_fails():
    today = date.today()
    with pytest.raises(ValidationError):
        ContractCreateSchema(
            title="Same Day",
            start_date=today,
            end_date=today,
            required_frequency_per_week=3,
        )


def test_frequency_zero_fails():
    today = date.today()
    with pytest.raises(ValidationError, match="Frequency must be between 1 and 7"):
        ContractCreateSchema(
            title="Zero Freq",
            start_date=today,
            end_date=today + timedelta(days=10),
            required_frequency_per_week=0,
        )


def test_frequency_eight_fails():
    today = date.today()
    with pytest.raises(ValidationError, match="Frequency must be between 1 and 7"):
        ContractCreateSchema(
            title="Over Freq",
            start_date=today,
            end_date=today + timedelta(days=10),
            required_frequency_per_week=8,
        )


def test_frequency_seven_passes():
    today = date.today()
    schema = ContractCreateSchema(
        title="Every Day",
        start_date=today,
        end_date=today + timedelta(days=7),
        required_frequency_per_week=7,
    )
    assert schema.required_frequency_per_week == 7


def test_empty_title_fails():
    today = date.today()
    with pytest.raises(ValidationError, match="Title cannot be empty"):
        ContractCreateSchema(
            title="   ",
            start_date=today,
            end_date=today + timedelta(days=10),
            required_frequency_per_week=3,
        )


def test_title_stripped_of_whitespace():
    today = date.today()
    schema = ContractCreateSchema(
        title="  Morning Run  ",
        start_date=today,
        end_date=today + timedelta(days=10),
        required_frequency_per_week=3,
    )
    assert schema.title == "Morning Run"


# ─── LogCreateSchema ─────────────────────────────────────────────────────────

def test_valid_log_schema_passes():
    schema = LogCreateSchema(completed_date=date.today())
    assert schema.completed_date == date.today()


def test_log_schema_parses_iso_string():
    schema = LogCreateSchema(completed_date="2025-01-15")
    assert schema.completed_date == date(2025, 1, 15)


def test_invalid_date_string_fails():
    with pytest.raises(ValidationError):
        LogCreateSchema(completed_date="not-a-date")
