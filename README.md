## Stage 3: dashboard and interview setup

Sign in, then visit `/dashboard` or choose **Start interview**. The dashboard aggregates interview and answer data for the signed-in user only. Interview setup validates the job role, interview type, experience level, difficulty, question count and duration, then retains the choices in the signed-in session for the live-interview stage.

If the job-role list is empty, load starter roles with `python -m interview_ai.database.seed_questions`.

Run the test suite with `pytest -q interview_ai/tests`.
