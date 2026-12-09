import random
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from interview_ai.app import db
from interview_ai.models import Feedback, Interview, InterviewAnswer, JobRole, Question
from interview_ai.routes.decorators import login_required
from interview_ai.services.scoring import score_answer, summarize_answers


interview_bp = Blueprint("interview", __name__, url_prefix="/interview")
INTERVIEW_TYPES = ["Technical Interview", "HR Interview", "Communication Interview", "Mixed Interview"]
EXPERIENCE_LEVELS = ["Fresher", "Entry Level", "Intermediate"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]
QUESTION_COUNTS = [5, 10, 15]
DURATIONS = [10, 15, 20]
ANSWER_MAX_LENGTH = 10000


def _owned_interview(interview_id):
    return Interview.query.filter_by(id=interview_id, user_id=session.get("user_id")).first_or_404()


def _finish_interview(interview):
    answers = InterviewAnswer.query.filter_by(interview_id=interview.id).order_by(InterviewAnswer.id.asc()).all()
    summary = summarize_answers(answers)
    interview.overall_score = summary["overall_score"]
    interview.status = "completed"
    if interview.feedback is None:
        db.session.add(Feedback(interview=interview, strengths=summary["strengths"],
                                weaknesses=summary["weaknesses"], recommendations=summary["recommendations"]))
    else:
        interview.feedback.strengths = summary["strengths"]
        interview.feedback.weaknesses = summary["weaknesses"]
        interview.feedback.recommendations = summary["recommendations"]
    db.session.commit()
    session.pop(f"interview_questions_{interview.id}", None)
    session.pop(f"interview_started_{interview.id}", None)
    session.pop("pending_interview_setup", None)


@interview_bp.route("/setup", methods=["GET", "POST"])
@login_required
def setup():
    roles = JobRole.query.order_by(JobRole.role_name.asc()).all()
    if request.method == "POST":
        try:
            role_id = int(request.form.get("job_role_id", ""))
            question_count = int(request.form.get("question_count", ""))
            duration = int(request.form.get("duration_minutes", ""))
        except (TypeError, ValueError):
            flash("Choose valid interview setup options.", "danger")
            return render_template("interview_setup.html", roles=roles, types=INTERVIEW_TYPES,
                                   experience_levels=EXPERIENCE_LEVELS, difficulties=DIFFICULTIES,
                                   question_counts=QUESTION_COUNTS, durations=DURATIONS), 400

        role = db.session.get(JobRole, role_id)
        interview_type = request.form.get("interview_type", "")
        experience_level = request.form.get("experience_level", "")
        difficulty = request.form.get("difficulty", "")
        errors = []
        if role is None:
            errors.append("Select an available job role.")
        if interview_type not in INTERVIEW_TYPES:
            errors.append("Select a valid interview type.")
        if experience_level not in EXPERIENCE_LEVELS:
            errors.append("Select a valid experience level.")
        if difficulty not in DIFFICULTIES:
            errors.append("Select a valid difficulty.")
        if question_count not in QUESTION_COUNTS:
            errors.append("Choose 5, 10 or 15 questions.")
        if duration not in DURATIONS:
            errors.append("Choose a 10, 15 or 20 minute duration.")
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("interview_setup.html", roles=roles, types=INTERVIEW_TYPES,
                                   experience_levels=EXPERIENCE_LEVELS, difficulties=DIFFICULTIES,
                                   question_counts=QUESTION_COUNTS, durations=DURATIONS), 400

        session["pending_interview_setup"] = {
            "job_role_id": role.id,
            "job_role": role.role_name,
            "interview_type": interview_type,
            "experience_level": experience_level,
            "difficulty": difficulty,
            "question_count": question_count,
            "duration_minutes": duration,
        }
        flash("Interview setup saved. Ready to begin.", "success")
        return redirect(url_for("interview.setup"))

    return render_template(
        "interview_setup.html", roles=roles, types=INTERVIEW_TYPES,
        experience_levels=EXPERIENCE_LEVELS, difficulties=DIFFICULTIES,
        question_counts=QUESTION_COUNTS, durations=DURATIONS,
        pending_setup=session.get("pending_interview_setup"),
    )


@interview_bp.post("/start")
@login_required
def start():
    setup = session.get("pending_interview_setup")
    if not setup:
        flash("Choose your interview options before starting.", "warning")
        return redirect(url_for("interview.setup"))

    role = db.session.get(JobRole, setup.get("job_role_id"))
    if role is None:
        session.pop("pending_interview_setup", None)
        flash("That job role is no longer available. Please set up your interview again.", "danger")
        return redirect(url_for("interview.setup"))

    pool = Question.query.filter_by(job_role_id=role.id, difficulty=setup["difficulty"]).all()
    if not pool:
        pool = Question.query.filter_by(job_role_id=role.id).all()
    if not pool:
        flash("There are no questions for this role yet. Please try another role or load the question bank.", "warning")
        return redirect(url_for("interview.setup"))

    selected = random.sample(pool, min(setup["question_count"], len(pool)))
    interview = Interview(
        user_id=session["user_id"], job_role_id=role.id,
        interview_type=setup["interview_type"], difficulty=setup["difficulty"],
        total_questions=len(selected), status="in_progress",
    )
    db.session.add(interview)
    db.session.commit()
    session[f"interview_questions_{interview.id}"] = [question.id for question in selected]
    session[f"interview_started_{interview.id}"] = int(datetime.utcnow().timestamp())
    flash(f"Your session contains {len(selected)} available question(s). Take your time.", "info")
    return redirect(url_for("interview.live", interview_id=interview.id))


@interview_bp.get("/<int:interview_id>/live")
@login_required
def live(interview_id):
    interview = _owned_interview(interview_id)
    if interview.status != "in_progress":
        return redirect(url_for("interview.result", interview_id=interview.id))
    question_ids = session.get(f"interview_questions_{interview.id}", [])
    if not question_ids:
        flash("This interview session has expired. Start a new practice session.", "warning")
        return redirect(url_for("interview.setup"))
    answered_ids = {answer.question_id for answer in InterviewAnswer.query.filter_by(interview_id=interview.id).all()}
    next_id = next((question_id for question_id in question_ids if question_id not in answered_ids), None)
    if next_id is None:
        _finish_interview(interview)
        return redirect(url_for("interview.result", interview_id=interview.id))

    question = db.session.get(Question, next_id)
    if question is None:
        flash("A question in this session is no longer available.", "danger")
        return redirect(url_for("interview.setup"))
    setup = session.get("pending_interview_setup", {})
    duration_minutes = setup.get("duration_minutes", 10)
    started_at = session.get(f"interview_started_{interview.id}", int(datetime.utcnow().timestamp()))
    remaining_seconds = max(0, duration_minutes * 60 - (int(datetime.utcnow().timestamp()) - started_at))
    return render_template("interview_live.html", interview=interview, question=question,
                           question_number=len(answered_ids) + 1, remaining_seconds=remaining_seconds)


@interview_bp.post("/<int:interview_id>/answer")
@login_required
def answer(interview_id):
    interview = _owned_interview(interview_id)
    if interview.status != "in_progress":
        return redirect(url_for("interview.result", interview_id=interview.id))
    question_ids = session.get(f"interview_questions_{interview.id}", [])
    answered_ids = {item.question_id for item in InterviewAnswer.query.filter_by(interview_id=interview.id).all()}
    current_id = next((item for item in question_ids if item not in answered_ids), None)
    if current_id is None:
        flash("There are no unanswered questions in this session.", "info")
        return redirect(url_for("interview.live", interview_id=interview.id))
    text = request.form.get("answer", "").strip()
    if not text:
        flash("Write a response before continuing. You can also finish the session early.", "warning")
        return redirect(url_for("interview.live", interview_id=interview.id))
    if len(text) > ANSWER_MAX_LENGTH:
        flash(f"Keep your response under {ANSWER_MAX_LENGTH} characters.", "danger")
        return redirect(url_for("interview.live", interview_id=interview.id))
    question = db.session.get(Question, current_id)
    scores = score_answer(text, question)
    db.session.add(InterviewAnswer(
        interview_id=interview.id, question_id=question.id, student_answer=text,
        relevance_score=scores["relevance_score"], completeness_score=scores["completeness_score"],
        keyword_score=scores["keyword_score"], clarity_score=scores["clarity_score"], feedback=scores["feedback"],
    ))
    db.session.commit()
    if len(answered_ids) + 1 >= len(question_ids):
        _finish_interview(interview)
        flash("Practice complete. Review your learning summary below.", "success")
        return redirect(url_for("interview.result", interview_id=interview.id))
    return redirect(url_for("interview.live", interview_id=interview.id))


@interview_bp.post("/<int:interview_id>/finish")
@login_required
def finish(interview_id):
    interview = _owned_interview(interview_id)
    if interview.status == "in_progress":
        _finish_interview(interview)
    flash("Your practice session has been saved.", "success")
    return redirect(url_for("interview.result", interview_id=interview.id))


@interview_bp.get("/<int:interview_id>/result")
@login_required
def result(interview_id):
    interview = _owned_interview(interview_id)
    if interview.status != "completed":
        return redirect(url_for("interview.live", interview_id=interview.id))
    answers = InterviewAnswer.query.filter_by(interview_id=interview.id).order_by(InterviewAnswer.id.asc()).all()
    return render_template("interview_result.html", interview=interview, answers=answers)
