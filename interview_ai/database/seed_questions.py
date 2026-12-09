"""Seed data for initial job roles and sample questions."""

from interview_ai.app import create_app, db
from interview_ai.models import JobRole, Question


ROLES = [
    ("Python Developer", "Develops applications using Python and its ecosystems."),
    ("Java Developer", "Builds applications using Java and related frameworks."),
    ("Web Developer", "Creates web applications and maintains web systems."),
    ("Frontend Developer", "Develops responsive user interfaces for the web."),
    ("Backend Developer", "Builds server-side APIs, services and databases."),
    ("Data Analyst", "Analyses data to generate business insights."),
    ("Software Tester", "Plans and executes software testing activities."),
    ("Database Administrator", "Maintains databases, security and performance."),
    ("HR Executive", "Supports recruitment and human resource operations."),
    ("Digital Marketing Executive", "Plans and executes digital marketing campaigns."),
]

QUESTIONS = {
    "Python Developer": ("What is Python?", "Python is a high-level, interpreted general-purpose programming language known for readable syntax.", "Easy", "Python is|high-level|interpreted|readable|applications"),
    "Java Developer": ("What is the JVM?", "The Java Virtual Machine executes Java bytecode and provides platform independence.", "Easy", "JVM|bytecode|platform independence|runtime"),
    "Web Developer": ("What is HTTP?", "HTTP is an application protocol used for communication between web clients and servers.", "Easy", "HTTP|protocol|client|server|request|response"),
    "Frontend Developer": ("What is responsive web design?", "Responsive design makes interfaces adapt to different screen sizes and devices.", "Easy", "responsive|CSS|screen size|mobile|flexible"),
    "Backend Developer": ("What is an API?", "An API defines how applications communicate through structured requests and responses.", "Easy", "API|requests|responses|interface|integration"),
    ("Data Analyst", "What is data cleaning?", "Data cleaning identifies and fixes missing, duplicate or inconsistent data.", "Easy", "cleaning|missing|duplicates|validation|consistency"),
}


def seed_database():
    app = create_app("development")
    with app.app_context():
        for name, description in ROLES:
            role = JobRole.query.filter_by(role_name=name).first()
            if not role:
                role = JobRole(role_name=name, description=description)
                db.session.add(role)
                db.session.flush()

            if name in QUESTIONS:
                question_text, answer, difficulty, keywords = QUESTIONS[name]
                exists = Question.query.filter_by(job_role_id=role.id, question_text=question_text).first()
                if not exists:
                    db.session.add(Question(job_role_id=role.id, question_text=question_text, category=name, difficulty=difficulty, expected_answer=answer, keywords=keywords))

        db.session.commit()
        print("InterviewAI seed data added successfully.")


if __name__ == "__main__":
    seed_database()
