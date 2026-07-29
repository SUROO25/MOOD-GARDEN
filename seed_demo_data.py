"""
Optional helper: populates the database with a demo student, a demo
psychologist, and a week of sample check-ins so the dashboard/charts and
psychologist portal have something to show immediately.

Usage:
    python seed_demo_data.py
"""
import random
from datetime import datetime, timedelta

from app import create_app
from extensions import db
from models import User, CheckIn, WellnessLog
from app.ml.wellness_engine import compute_wellness

app = create_app()

DEMO_STUDENT_EMAIL = "demo.student@example.com"
DEMO_PSYCH_EMAIL = "demo.counselor@example.com"
DEMO_PASSWORD = "password123"


def seed():
    with app.app_context():
        student = User.query.filter_by(email=DEMO_STUDENT_EMAIL).first()
        if not student:
            student = User(name="Asha Kumar", email=DEMO_STUDENT_EMAIL, role="student", share_with_psychologist=True)
            student.set_password(DEMO_PASSWORD)
            db.session.add(student)
            db.session.commit()
            print(f"Created demo student: {DEMO_STUDENT_EMAIL} / {DEMO_PASSWORD}")
        else:
            print("Demo student already exists.")

        psych = User.query.filter_by(email=DEMO_PSYCH_EMAIL).first()
        if not psych:
            psych = User(name="Dr. Rao", email=DEMO_PSYCH_EMAIL, role="psychologist")
            psych.set_password(DEMO_PASSWORD)
            db.session.add(psych)
            db.session.commit()
            print(f"Created demo psychologist: {DEMO_PSYCH_EMAIL} / {DEMO_PASSWORD}")
        else:
            print("Demo psychologist already exists.")

        if WellnessLog.query.filter_by(user_id=student.id).count() > 0:
            print("Demo student already has check-in history — skipping seed data.")
            return

        emojis = ["😀", "😌", "😐", "😔", "😫"]
        base_time = datetime.utcnow() - timedelta(days=14)
        for i in range(14):
            ts = base_time + timedelta(days=i, hours=random.randint(8, 20))
            emoji = random.choice(emojis)
            sleep_hours = round(random.uniform(4.5, 8.5), 1)
            screen_hours = round(random.uniform(3, 8), 1)
            activity_minutes = round(random.uniform(0, 45), 0)

            from app.ml.wellness_engine import score_emoji_mood
            mood_score = score_emoji_mood(emoji)

            checkin = CheckIn(
                user_id=student.id, type="emoji", emoji=emoji, mood_score=mood_score,
                sleep_hours=sleep_hours, screen_time_hours=screen_hours,
                activity_minutes=activity_minutes, timestamp=ts,
            )
            db.session.add(checkin)

            scores = compute_wellness(mood_score, sleep_hours, screen_hours, activity_minutes)
            log = WellnessLog(
                user_id=student.id, stress_level=scores["stress_level"], wellness_score=scores["wellness_score"],
                sleep_score=scores["sleep_score"], screen_score=scores["screen_score"],
                activity_score=scores["activity_score"], mood_score=scores["mood_score"],
                category=scores["category"], mood_trend="Stable", timestamp=ts,
            )
            db.session.add(log)

        db.session.commit()
        print("Seeded 14 days of demo check-ins for the demo student.")


if __name__ == "__main__":
    seed()
