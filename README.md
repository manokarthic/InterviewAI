## Stage 3: dashboard and interview setup

Sign in, then visit `/dashboard` or choose **Start interview**. The dashboard aggregates interview and answer data for the signed-in user only. Interview setup validates the job role, interview type, experience level, difficulty, question count and duration, then retains the choices in the signed-in session for the live-interview stage.

## Stage 4: live mock interviews

After saving an interview setup, click **Begin interview** to start a role-based question session. Answers are saved to the signed-in user's interview record and reviewed on the results page. Scores are deterministic text-based learning signals and may miss context; they are not factual correctness guarantees or hiring assessments. No external AI service is called and no audio/video is recorded.

## Stage 5: question bank

Signed-in learners can browse `/question-bank`, filter prompts by role or difficulty, and search question text. Reference answers are hidden in the question bank to avoid spoilers and are visible during completed interview review. The results list is capped at 200 questions per request.

If the job-role list is empty, load starter roles with `python -m interview_ai.database.seed_questions`. Run the test suite with `pytest -q interview_ai/tests`.
