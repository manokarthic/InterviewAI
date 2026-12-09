# InterviewAI

AI-powered mock interview practice system built with Flask, SQLite and open-source NLP.

## Stage 1 and Stage 2 setup

### Installation

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r interview_ai/requirements.txt
pip install -r interview_ai/tests/requirements.txt
```

### Initialize and seed the database

```bash
python -m interview_ai.database.init_db
python -m interview_ai.database.seed_questions
```

### Run the application

```bash
python -m interview_ai.app
```

Open `http://127.0.0.1:5000/`. Registration and login are available from the landing-page navigation. Registration hashes passwords using Werkzeug; POST forms include CSRF protection.

Set a strong `SECRET_KEY` environment variable before production deployment. In production also serve over HTTPS so secure session cookies can be used.

### Run tests

```bash
pytest -q interview_ai/tests
```

Stage 2 provides the responsive landing page, registration, login and logout. The remainder of the application will be built in the following stages.
