import json
from datetime import datetime

from flask import Blueprint, render_template, session
from sqlalchemy import func

from interview_ai.app import db
from interview_ai.models import Interview, InterviewAnswer, JobRole, User
from interview_ai.routes.decorators import login_required


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/dashboard")
@login_required
def dashboard():
    user = db.session.get(User, session["user_id"])
    if user is None:
        session.clear()
        return render_template("login.html"), 401

    interviews_query = Interview.query.filter_by(user_id=user.id)
    completed = interviews_query.filter_by(status="completed").order_by(Interview.created_at.asc()).all()
    all_interviews = interviews_query.order_by(Interview.created_at.desc())
    recent_interviews = all_interviews.limit(5).all()

    average_score = db.session.query(func.avg(Interview.overall_score)).filter(
        Interview.user_id == user.id,
        Interview.status == "completed",
        Interview.overall_score.isnot(None),
    ).scalar()
    questions_practiced = db.session.query(func.count(InterviewAnswer.id)).join(
        Interview, InterviewAnswer.interview_id == Interview.id
    ).filter(Interview.user_id == user.id).scalar() or 0

    improvement = None
    if len(completed) >= 2:
        first_score = completed[0].overall_score
        last_score = completed[-1].overall_score
        if first_score is not None and last_score is not None:
            improvement = round(last_score - first_score, 1)

    chart_interviews = [item for item in completed if item.overall_score is not None][-8:]
    chart_labels = [item.created_at.strftime("%b %d") for item in chart_interviews]
    chart_scores = [round(item.overall_score, 1) for item in chart_interviews]

    recommended_skills = []
    scored_answers = InterviewAnswer.query.join(Interview).filter(
        Interview.user_id == user.id,
        InterviewAnswer.completeness_score.isnot(None),
    ).all()
    if scored_answers:
        skill_averages = {}
        for answer in scored_answers:
            category = answer.question.category if answer.question else "Practice"
            skill_averages.setdefault(category, []).append(answer.completeness_score)
        recommended_skills = [
            {"name": name, "score": round(sum(scores) / len(scores))}
            for name, scores in sorted(skill_averages.items(), key=lambda entry: sum(entry[1]) / len(entry[1]))[:3]
        ]

    return render_template(
        "dashboard.html",
        user=user,
        total_interviews=interviews_query.count(),
        average_score=round(average_score, 1) if average_score is not None else None,
        questions_practiced=questions_practiced,
        improvement=improvement,
        recent_interviews=recent_interviews,
        recommended_skills=recommended_skills,
        chart_labels=json.dumps(chart_labels),
        chart_scores=json.dumps(chart_scores),
        now=datetime.utcnow(),
    )
