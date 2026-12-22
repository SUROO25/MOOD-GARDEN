from flask import Blueprint, jsonify

from app.utils.common import current_user_required
from models import CheckIn, User, WellnessLog

psychologist_bp = Blueprint("psychologist", __name__)


def _consenting():
    return User.query.filter_by(role="student", share_with_psychologist=True)


@psychologist_bp.get("/students")
@current_user_required("psychologist")
def students(_user):
    result = []
    for student in _consenting().order_by(User.name):
        log = WellnessLog.query.filter_by(user_id=student.id).order_by(WellnessLog.timestamp.desc()).first()
        check = CheckIn.query.filter_by(user_id=student.id).order_by(CheckIn.timestamp.desc()).first()
        result.append({"id": student.id, "name": student.name, "email": student.email,
                       "latest_category": log.category if log else None,
                       "last_checkin": check.timestamp.isoformat() if check else None})
    return jsonify({"students": result})


@psychologist_bp.get("/students/<student_id>/report")
@current_user_required("psychologist")
def report(_user, student_id):
    student = _consenting().filter_by(id=student_id).first()
    if not student:
        return jsonify({"error": "student not found or consent not given"}), 404
    logs = WellnessLog.query.filter_by(user_id=student.id).order_by(WellnessLog.timestamp).all()
    checks = CheckIn.query.filter_by(user_id=student.id).order_by(CheckIn.timestamp.desc()).limit(10).all()
    return jsonify({"student": {"name": student.name, "email": student.email},
                    "mood_trend": logs[-1].mood_trend if logs else "Stable",
                    "wellness_history": [log.to_dict() for log in logs[-60:]],
                    "recent_checkins": [c.to_dict() for c in checks]})
