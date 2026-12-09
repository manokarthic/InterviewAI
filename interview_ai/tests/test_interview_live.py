import pytest
from werkzeug.security import generate_password_hash

from interview_ai.app import db
from interview_ai.models import Interview, InterviewAnswer, JobRole, Question, User


@pytest.fixture()
def active_interview(client, app):
    with app.app_context():
        role = JobRole(role_name="Test Engineer", description="Testing role")
        user = User(name="Taylor Learner", email="taylor@example.com", password_hash=generate_password_hash("test-password"))
        db.session.add_all([role, user])
        db.session.flush()
        question = Question(job_role_id=role.id, question_text="What is a unit test?", category="Testing",
                            difficulty="Easy", expected_answer="A unit test checks a small isolated unit of code.",
                            keywords="unit|isolated|code|test")
        db.session.add(question)
        db.session.flush()
        interview = Interview(user_id=user.id, job_role_id=role.id, interview_type="Technical Interview",
                              difficulty="Easy", total_questions=1, status="in_progress")
        db.session.add(interview)
        db.session.commit()
        ids = user.id, interview.id, question.id
    user_id, interview_id, question_id = ids
    with client.session_transaction() as browser_session:
        browser_session["user_id"] = user_id
        browser_session["interview_questions_" + str(interview_id)] = [question_id]
        browser_session["interview_started_" + str(interview_id)] = 1
    return client, app, interview_id


def test_live_interview_requires_owner_login(client):
    assert client.get("/interview/1/live").status_code == 302


def test_answer_completes_interview_and_shows_result(active_interview):
    client, app, interview_id = active_interview
    response = client.post(f"/interview/{interview_id}/answer", data={
        "answer": "A unit test checks a small isolated unit of code and helps find regressions."
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Your interview review" in response.data
    assert b"View reference answer" in response.data
    with app.app_context():
        interview = db.session.get(Interview, interview_id)
        assert interview.status == "completed"
        assert interview.overall_score is not None
        assert InterviewAnswer.query.filter_by(interview_id=interview_id).count() == 1


def test_answer_rejects_empty_response(active_interview):
    client, _, interview_id = active_interview
    response = client.post(f"/interview/{interview_id}/answer", data={"answer": ""}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Write a response before continuing" in response.data


def test_interview_is_private_to_owner(active_interview):
    client, _, interview_id = active_interview
    with client.session_transaction() as browser_session:
        browser_session["user_id"] = -100
    assert client.get(f"/interview/{interview_id}/live").status_code == 404


def test_start_requires_saved_setup(active_interview):
    client, _, _ = active_interview
    response = client.post("/interview/start", follow_redirects=True)
    assert response.status_code == 200
    assert b"Choose your interview options before starting" in response.data
