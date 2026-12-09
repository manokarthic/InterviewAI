## Stage 5: question bank and application integration

Signed-in learners can browse the role-based question bank at `/question-bank`, filter by role and difficulty, and search question prompts. Reference answers are not shown in the bank to avoid spoilers; they are available during review after a practice session. The page caps each result set at 200 items.

The application factory registers the dashboard, interview, and question-bank routes. Run the tests with `pytest -q interview_ai/tests`.
