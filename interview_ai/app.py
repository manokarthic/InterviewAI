from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from interview_ai.config import config_by_name


db = SQLAlchemy()


def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name["development"]))

    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return {
            "application": "InterviewAI",
            "stage": 1,
            "status": "Database initialized",
        }

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
