from flask import Blueprint, jsonify

from app.utils.common import current_user_required, json_body
from extensions import db
from models import ActivityCompletion

activities_bp = Blueprint("activities", __name__)

# (title, first day, last day, daily activities)
PHASES = (
    ("Awareness", 1, 15, ["Daily mood check-in", "5 minutes of slow breathing", "Write one thing you noticed today"]),
    ("Healthy Routine", 16, 30, ["Sleep at a fixed time", "20 minute walk", "Drink enough water"]),
    ("Stress Management", 31, 45, ["10 minute meditation", "Gentle stretching", "One screen-free hour"]),
    ("Lifestyle Optimization", 46, 60, ["30 minutes of movement", "Connect with a friend", "Plan tomorrow"]),
)
LIBRARY = [
    {"key": key, "name": name, "duration_min": minutes} for key, name, minutes in (
        ("breathing", "Breathing exercise", 5), ("meditation", "Meditation", 10), ("stretching", "Stretching", 10),
        ("walking", "Walking", 20), ("yoga", "Yoga", 20), ("music", "Calming music", 15),
        ("relaxation", "Relaxation", 10), ("hydration", "Hydration break", 2))
]


def _today(user):
    day = user.program_day()
    return day, next(p for p in PHASES if p[1] <= day <= p[2])


@activities_bp.get("/program")
@current_user_required()
def program(user):
    day, (title, first, last, names) = _today(user)
    done = {c.activity_name for c in ActivityCompletion.query.filter_by(user_id=user.id, day_number=day)}
    return jsonify({"day": day, "total_days": 60, "phase_title": title, "phase_range": [first, last],
                    "todays_activities": [{"name": n, "completed": n in done} for n in names]})


@activities_bp.post("/program/complete")
@current_user_required()
def complete(user):
    name = json_body().get("activity_name")
    day, phase = _today(user)
    if name not in phase[3]:
        return jsonify({"error": "unknown activity"}), 400
    if not ActivityCompletion.query.filter_by(user_id=user.id, day_number=day, activity_name=name).first():
        db.session.add(ActivityCompletion(user_id=user.id, day_number=day, activity_name=name))
        db.session.commit()
    return jsonify({"message": "completed"})


@activities_bp.get("/library")
@current_user_required()
def library(user):
    return jsonify({"activities": LIBRARY})


@activities_bp.get("/progress")
@current_user_required()
def progress(user):
    items = (ActivityCompletion.query.filter_by(user_id=user.id)
             .order_by(ActivityCompletion.completed_at.desc()).all())
    return jsonify({"total_completed": len(items), "active_days": len({i.completed_at.date() for i in items}),
                    "recent": [i.to_dict() for i in items[:20]]})
