"""
conftest.py — Shared pytest fixtures
"""
import pytest
from app import create_app, db as _db


@pytest.fixture(scope="session")
def app():
    app = create_app("testing")
    return app


@pytest.fixture(scope="function", autouse=False)
def clean_db(app):
    with app.app_context():
        _db.create_all()
        yield
        _db.session.remove()
        _db.drop_all()
