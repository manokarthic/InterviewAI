from flask import Blueprint, request, render_template

from interview_ai.models import JobRole, Question
from interview_ai.routes.decorators import login_required


question_bank_bp = Blueprint("question_bank", __name__, url_prefix="/question-bank")


@question_bank_bp.get("")
@login_required
def index():
    roles = JobRole.query.order_by(JobRole.role_name.asc()).all()
    role_id = request.args.get("role", type=int)
    difficulty = request.args.get("difficulty", "").strip()
    search = request.args.get("q", "").strip()[:100]

    query = Question.query.join(JobRole)
    if role_id and any(role.id == role_id for role in roles):
        query = query.filter(Question.job_role_id == role_id)
    else:
        role_id = None
    if difficulty in {"Easy", "Medium", "Hard"}:
        query = query.filter(Question.difficulty == difficulty)
    else:
        difficulty = ""
    if search:
        query = query.filter(Question.question_text.ilike(f"%{search}%"))

    questions = query.order_by(JobRole.role_name.asc(), Question.category.asc(), Question.id.asc()).limit(200).all()
    return render_template(
        "question_bank.html", roles=roles, questions=questions,
        selected_role=role_id, selected_difficulty=difficulty, search=search,
    )
