"""
Unit Tests — AI Service

Tests mock mode returns valid structured responses,
and that AI output is validated by Pydantic before use.
"""
import pytest
from app import create_app


@pytest.fixture
def app():
    app = create_app("testing")  # AI_MOCK_MODE=True in testing config
    return app


def test_recommendation_mock_returns_fitness_suggestion(app):
    with app.app_context():
        from app.services.ai_service import get_habit_recommendation
        result = get_habit_recommendation("I want to get fit")

        assert "title" in result
        assert "frequency" in result
        assert "description" in result
        assert 1 <= result["frequency"] <= 7


def test_recommendation_mock_returns_reading_suggestion(app):
    with app.app_context():
        from app.services.ai_service import get_habit_recommendation
        result = get_habit_recommendation("I want to read more books")

        assert "title" in result
        assert isinstance(result["frequency"], int)


def test_risk_mock_high_for_high_frequency(app):
    with app.app_context():
        from app.services.ai_service import analyze_contract_risk
        result = analyze_contract_risk({
            "title": "Daily Marathon Training",
            "required_frequency_per_week": 7,
            "start_date": "2025-01-01",
            "end_date": "2025-03-01",
        })

        assert result["risk_level"] == "HIGH"
        assert "reason" in result
        assert len(result["reason"]) > 10


def test_risk_mock_low_for_low_frequency(app):
    with app.app_context():
        from app.services.ai_service import analyze_contract_risk
        result = analyze_contract_risk({
            "title": "Weekly Walk",
            "required_frequency_per_week": 2,
            "start_date": "2025-01-01",
            "end_date": "2025-02-01",
        })

        assert result["risk_level"] == "LOW"


def test_risk_level_is_valid_enum_value(app):
    with app.app_context():
        from app.services.ai_service import analyze_contract_risk
        result = analyze_contract_risk({
            "title": "Test",
            "required_frequency_per_week": 4,
            "start_date": "2025-01-01",
            "end_date": "2025-02-01",
        })

        assert result["risk_level"] in ("LOW", "MEDIUM", "HIGH")


def test_empty_goal_handled_gracefully(app):
    """AI service does accept empty strings — route layer handles empty validation."""
    with app.app_context():
        from app.services.ai_service import get_habit_recommendation
        result = get_habit_recommendation("")
        assert "title" in result  # Mock returns a default
