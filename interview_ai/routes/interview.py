from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from interview_ai.app import db
from interview_ai.models import Interview, JobRole
from interview_ai.routes.decorators import login_required


interview_bp = Blueprint("interview", __name__, url_prefix="/interview")
INTERVIEW_TYPES = ["Technical Interview", "HR Interview", "Communication Interview", "Mixed Interview"]
EXPERIENCE_LEVELS = ["Fresher", "Entry Level", "Intermediate"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]
QUESTION_COUNTS = [5, 10, 15]
DURATIONS = [10, 15, 20]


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

        # Keep setup choices together until the live interview stage consumes them.
        session["pending_interview_setup"] = {
            "job_role_id": role.id,
            "job_role": role.role_name,
            "interview_type": interview_type,
            "experience_level": experience_level,
            "difficulty": difficulty,
            "question_count": question_count,
            "duration_minutes": duration,
        }
        flash("Your interview setup is ready. The live interview will begin in the next stage.", "success")
        return redirect(url_for("interview.setup"))

    return render_template(
        "interview_setup.html", roles=roles, types=INTERVIEW_TYPES,
        experience_levels=EXPERIENCE_LEVELS, difficulties=DIFFICULTIES,
        question_counts=QUESTION_COUNTS, durations=DURATIONS,
        pending_setup=session.get("pending_interview_setup"),
    )
