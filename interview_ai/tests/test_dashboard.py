import pytest
from werkzeug.security import generate_password_hash

from interview_ai.app import db
from interview_ai.models import Interview, JobRole, User


@pytest.fixture()
def logged_in_client(client, app):
    with app.app_context():
        role = JobRole(role_name="Python Developer", description="Python applications")
        user = User(name="Jamie Student", email="jamie@example.com", password_hash=generate_password_hash("test-password"))
        db.session.add_all([role, user])
        db.session.commit()
        user_id = user.id
    with client.session_transaction() as browser_session:
        browser_session["user_id"] = user_id
        browser_session["user_name"] = "Jamie Student"
    return client


def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.location


def test_dashboard_shows_empty_database_stats(logged_in_client):
    response = logged_in_client.get("/dashboard")
    assert response.status_code == 200
    assert b"Welcome back, Jamie!" in response.data
    assert b"Questions practiced" in response.data
    assert b"No interviews yet" in response.data


def test_interview_setup_saves_valid_configuration(logged_in_client, app):
    response = logged_in_client.post("/interview/setup", data={
        "job_role_id": "1",
        "interview_type": "Technical Interview",
        "experience_level": "Fresher",
        "difficulty": "Easy",
        "question_count": "5",
        "duration_minutes": "10",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Setup saved" in response.data
    with logged_in_client.session_transaction() as browser_session:
        assert browser_session["pending_interview_setup"]["job_role"] == "Python Developer"
        assert browser_session["pending_interview_setup"]["question_count"] == 5
    with app.app_context():
        assert Interview.query.count() == 0


def test_interview_setup_rejects_invalid_configuration(logged_in_client):
    response = logged_in_client.post("/interview/setup", data={
        "job_role_id": "999",
        "interview_type": "unknown",
        "experience_level": "Fresher",
        "difficulty": "Easy",
        "question_count": "3",
        "duration_minutes": "99",
    })
    assert response.status_code == 400
    assert b"Choose 5, 10 or 15 questions" in response.data
