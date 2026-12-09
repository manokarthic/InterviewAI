"""Database initialization utility."""

from interview_ai.app import create_app, db


def init_database():
    app = create_app("development")
    with app.app_context():
        db.create_all()
        print("InterviewAI database initialized successfully.")


if __name__ == "__main__":
    init_database()
