from datetime import datetime

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

from interview_ai.config import config_by_name


db = SQLAlchemy()
csrf = CSRFProtect()


def create_app(config_name="development"):
    app = Flask(__name__)
    selected_config = config_by_name.get(config_name, config_by_name["development"])
    app.config.from_object(selected_config)

    if config_name == "production" and app.config["SECRET_KEY"] == "dev-only-change-me-before-deployment":
        raise RuntimeError("Set a strong SECRET_KEY environment variable for production.")

    db.init_app(app)
    csrf.init_app(app)

    # Import models before create_all so SQLAlchemy has registered every table.
    from interview_ai import models  # noqa: F401
    from interview_ai.routes.auth import auth_bp
    from interview_ai.routes.dashboard import dashboard_bp
    from interview_ai.routes.interview import interview_bp
    from interview_ai.routes.question_bank import question_bank_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(interview_bp)
    app.register_blueprint(question_bank_bp)
    app.context_processor(lambda: {"current_year": datetime.utcnow().year})

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return render_template("index.html")

    return app


if __name__ == "__main__":
    create_app().run()
