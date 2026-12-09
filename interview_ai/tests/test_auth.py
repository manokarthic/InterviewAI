import pytest
from werkzeug.security import check_password_hash

from interview_ai.app import db
from interview_ai.models import User


def register(client, email="student@example.com", password="safe-password-123"):
    return client.post("/register", data={
        "name": "Alex Student",
        "email": email,
        "password": password,
        "confirm_password": password,
        "qualification": "B.Sc. Computer Science",
        "college": "Example College",
    }, follow_redirects=True)


def test_registration_hashes_password_and_saves_profile(client, app):
    response = register(client)
    assert response.status_code == 200
    assert b"account has been created" in response.data
    with app.app_context():
        user = User.query.filter_by(email="student@example.com").one()
        assert user.password_hash != "safe-password-123"
        assert check_password_hash(user.password_hash, "safe-password-123")
        assert user.qualification == "B.Sc. Computer Science"


def test_duplicate_email_is_rejected(client):
    register(client)
    response = register(client)
    assert response.status_code == 400
    assert b"already exists" in response.data


def test_password_mismatch_is_rejected(client):
    response = client.post("/register", data={
        "name": "Alex Student", "email": "alex@example.com",
        "password": "safe-password-123", "confirm_password": "different-password",
    })
    assert response.status_code == 400
    assert b"do not match" in response.data


def test_login_and_logout(client, app):
    register(client)
    response = client.post("/login", data={
        "email": "student@example.com", "password": "safe-password-123", "remember": "on",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Welcome back" in response.data
    with client.session_transaction() as browser_session:
        assert browser_session["user_id"] == 1
        assert browser_session.permanent is True
    with app.app_context():
        assert User.query.count() == 1
    response = client.post("/logout", follow_redirects=True)
    assert response.status_code == 200
    with client.session_transaction() as browser_session:
        assert "user_id" not in browser_session


def test_invalid_login_uses_generic_message(client):
    response = client.post("/login", data={"email": "nobody@example.com", "password": "bad"})
    assert response.status_code == 401
    assert b"Email or password is incorrect" in response.data
