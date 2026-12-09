from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

from .app import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    qualification = db.Column(db.String(180), nullable=True)
    college = db.Column(db.String(180), nullable=True)
    preferred_role_id = db.Column(db.Integer, db.ForeignKey("job_roles.id"), nullable=True)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    preferred_role = db.relationship("JobRole", foreign_keys=[preferred_role_id])
    interviews = db.relationship("Interview", back_populates="user", cascade="all, delete-orphan")


class JobRole(db.Model):
    __tablename__ = "job_roles"

    id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)

    questions = db.relationship("Question", back_populates="job_role", cascade="all, delete-orphan")
    interviews = db.relationship("Interview", back_populates="job_role")


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    job_role_id = db.Column(db.Integer, db.ForeignKey("job_roles.id"), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    expected_answer = db.Column(db.Text, nullable=False)
    keywords = db.Column(db.Text, nullable=False, default="")

    job_role = db.relationship("JobRole", back_populates="questions")
    answers = db.relationship("InterviewAnswer", back_populates="question")


class Interview(db.Model):
    __tablename__ = "interviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    job_role_id = db.Column(db.Integer, db.ForeignKey("job_roles.id"), nullable=False)
    interview_type = db.Column(db.String(50), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    overall_score = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(20), default="in_progress", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship("User", back_populates="interviews")
    job_role = db.relationship("JobRole", back_populates="interviews")
    answers = db.relationship("InterviewAnswer", back_populates="interview", cascade="all, delete-orphan")
    feedback = db.relationship("Feedback", back_populates="interview", uselist=False, cascade="all, delete-orphan")


class InterviewAnswer(db.Model):
    __tablename__ = "interview_answers"

    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey("interviews.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    student_answer = db.Column(db.Text, nullable=False)
    relevance_score = db.Column(db.Float, nullable=True)
    completeness_score = db.Column(db.Float, nullable=True)
    keyword_score = db.Column(db.Float, nullable=True)
    clarity_score = db.Column(db.Float, nullable=True)
    feedback = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    interview = db.relationship("Interview", back_populates="answers")
    question = db.relationship("Question", back_populates="answers")


class Feedback(db.Model):
    __tablename__ = "feedback"

    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey("interviews.id"), unique=True, nullable=False)
    strengths = db.Column(db.Text, nullable=True)
    weaknesses = db.Column(db.Text, nullable=True)
    recommendations = db.Column(db.Text, nullable=True)

    interview = db.relationship("Interview", back_populates="feedback")
