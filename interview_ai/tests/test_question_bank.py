import pytest
from werkzeug.security import generate_password_hash

from interview_ai.app import db
from interview_ai.models import JobRole, Question, User


@pytest.fixture()
def question_bank_client(client, app):
    with app.app_context():
        role = JobRole(role_name="Bank Test Developer", description="Test role")
        user = User(name="Morgan Learner", email="morgan@example.com", password_hash=generate_password_hash("test-password"))
        db.session.add_all([role, user])
        db.session.flush()
        db.session.add(Question(job_role_id=role.id, question_text="How does an API work?", category="Backend",
                               difficulty="Easy", expected_answer="An API enables communication between software systems.",
                               keywords="API|communication|systems"))
        db.session.commit()
        user_id = user.id
    with client.session_transaction() as browser_session:
        browser_session["user_id"] = user_id
        browser_session["user_name"] = "Morgan Learner"
    return client


def test_question_bank_requires_login(client):
    response = client.get("/question-bank")
    assert response.status_code == 302


def test_question_bank_filters_questions_without_exposing_reference(question_bank_client):
    response = question_bank_client.get("/question-bank?difficulty=Easy&q=API")
    assert response.status_code == 200
    assert b"How does an API work?" in response.data
    assert b"An API enables communication" not in response.data


def test_question_bank_ignores_invalid_filters(question_bank_client):
    response = question_bank_client.get("/question-bank?difficulty=Impossible&role=999999")
    assert response.status_code == 200
    assert b"How does an API work?" in response.data
