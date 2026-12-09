import json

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
    interviews_query = Interview.query.filter_by(user_id=user.id)
    completed = interviews_query.filter_by(status="completed").order_by(Interview.created_at.asc()).all()
    recent_interviews = interviews_query.order_by(Interview.created_at.desc()).limit(5).all()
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
        if completed[0].overall_score is not None and completed[-1].overall_score is not None:
            improvement = round(completed[-1].overall_score - completed[0].overall_score, 1)

    chart_interviews = [item for item in completed if item.overall_score is not None][-8:]
    return render_template("dashboard.html", user=user,
        total_interviews=interviews_query.count(),
        average_score=round(average_score, 1) if average_score is not None else None,
        questions_practiced=questions_practiced,
        improvement=improvement,
        recent_interviews=recent_interviews,
        recommended_skills=[],
        chart_labels=json.dumps([item.created_at.strftime("%b %d") for item in chart_interviews]),
        chart_scores=json.dumps([round(item.overall_score, 1) for item in chart_interviews]),
    )
