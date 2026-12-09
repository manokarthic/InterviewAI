# InterviewAI

AI-powered mock interview practice system built with Flask, SQLite and open-source NLP.

## Stage 1 setup

### Installation

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r interview_ai/requirements.txt
pip install -r interview_ai/tests/requirements.txt
```

### Initialize and seed the database

```bash
python -m interview_ai.database.init_db
python -m interview_ai.database.seed_questions
```

### Run

```bash
python -m interview_ai.app
```

Open `http://127.0.0.1:5000/`.

### Test

```bash
pytest -q
```
