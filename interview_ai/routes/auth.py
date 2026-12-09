from email_validator import EmailNotValidError, validate_email
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from interview_ai.app import db
from interview_ai.models import User


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email_input = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        qualification = request.form.get("qualification", "").strip()
        college = request.form.get("college", "").strip()

        errors = []
        if not name or len(name) > 120:
            errors.append("Enter your name (up to 120 characters).")
        try:
            email = validate_email(email_input, check_deliverability=False).normalized
        except EmailNotValidError:
            errors.append("Enter a valid email address.")
            email = ""
        if email and User.query.filter_by(email=email).first():
            errors.append("An account with that email already exists.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        if len(password) > 128:
            errors.append("Password must be 128 characters or fewer.")
        if password != confirm_password:
            errors.append("The passwords do not match.")
        if len(qualification) > 180 or len(college) > 180:
            errors.append("Qualification and college names must be 180 characters or fewer.")

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("register.html"), 400

        user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            qualification=qualification or None,
            college=college or None,
        )
        db.session.add(user)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("We could not create your account. Please try again.", "danger")
            return render_template("register.html"), 500

        flash("Your account has been created. You can now sign in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email_input = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        try:
            email = validate_email(email_input, check_deliverability=False).normalized
        except EmailNotValidError:
            email = ""
        user = User.query.filter_by(email=email).first() if email else None

        if not user or not check_password_hash(user.password_hash, password):
            flash("Email or password is incorrect.", "danger")
            return render_template("login.html"), 401

        session.clear()
        session["user_id"] = user.id
        session["user_name"] = user.name
        session["is_admin"] = user.is_admin
        session.permanent = remember
        flash(f"Welcome back, {user.name.split()[0]}!", "success")
        return redirect(url_for("index"))

    return render_template("login.html")


@auth_bp.post("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("index"))
