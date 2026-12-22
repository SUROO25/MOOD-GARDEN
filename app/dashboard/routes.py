from datetime import datetime, timedelta

from flask import Blueprint, jsonify, request

from app.ml.wellness_engine import recommendations
from app.utils.common import current_user_required
from models import WellnessLog

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/summary")
@current_user_required()
def summary(user):
    latest = (WellnessLog.query.filter_by(user_id=user.id)
              .order_by(WellnessLog.timestamp.desc(), WellnessLog.id.desc()).first())
    if not latest:
        return jsonify({"has_data": False})
    data = latest.to_dict()
    return jsonify({"has_data": True, "latest": data, "mood_trend": latest.mood_trend,
                    "recommendations": recommendations(data)})


@dashboard_bp.get("/charts")
@current_user_required()
def charts(user):
    days = min(max(request.args.get("days", 30, type=int), 1), 365)
    logs = (WellnessLog.query
            .filter(WellnessLog.user_id == user.id,
                    WellnessLog.timestamp >= datetime.utcnow() - timedelta(days=days))
            .order_by(WellnessLog.timestamp).all())
    return jsonify({"labels": [log.timestamp.strftime("%d %b") for log in logs],
                    "wellness_score": [log.wellness_score for log in logs],
                    "stress_level": [log.stress_level for log in logs]})
