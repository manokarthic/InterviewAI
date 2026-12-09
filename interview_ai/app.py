from flask import Flask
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

    app.register_blueprint(auth_bp)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return app.render_template("index.html") if hasattr(app, "render_template") else __import__("flask").render_template("index.html")

    return app


if __name__ == "__main__":
    create_app().run()
