import math

from flask import Blueprint, jsonify

from app.ml.wellness_engine import (EMOJI_SCORES, compute_wellness, mood_trend, recommendations,
                                    score_emoji_mood, score_text_mood)
from app.utils.ai_responses import CRISIS_MESSAGE, is_crisis
from app.utils.common import current_user_required, json_body
from extensions import db
from models import CheckIn, WellnessLog

checkin_bp = Blueprint("checkin", __name__)
LIMITS = {"sleep_hours": 24, "screen_time_hours": 24, "activity_minutes": 1440}


def _save(user, kind, mood_score, data, emoji=None, text=None):
    extras = {}
    for key, maximum in LIMITS.items():
        value = data.get(key)
        if value is not None:
            if not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= maximum:
                return jsonify({"error": f"{key} must be between 0 and {maximum}"}), 400
        extras[key] = value

    scores = compute_wellness(mood_score, extras["sleep_hours"], extras["screen_time_hours"],
                              extras["activity_minutes"])
    recs = recommendations(scores)
    if is_crisis(text):
        recs.insert(0, {"trigger": "Please read", "category": "Get help now", "suggestions": [CRISIS_MESSAGE]})

    past = [c.mood_score for c in CheckIn.query.filter_by(user_id=user.id).order_by(CheckIn.timestamp)]
    db.session.add(CheckIn(user_id=user.id, type=kind, emoji=emoji, text=text, mood_score=mood_score, **extras))
    db.session.add(WellnessLog(user_id=user.id, mood_trend=mood_trend(past + [mood_score]), **scores))
    db.session.commit()
    return jsonify({"scores": scores, "recommendations": recs}), 201


@checkin_bp.post("/emoji")
@current_user_required()
def emoji_checkin(user):
    data = json_body()
    emoji = data.get("emoji")
    if not isinstance(emoji, str) or not emoji or len(emoji) > 10:
        return jsonify({"error": "choose an emoji"}), 400
    return _save(user, "emoji", score_emoji_mood(emoji), data, emoji=emoji)


@checkin_bp.post("/text")
@current_user_required()
def text_checkin(user):
    data = json_body()
    text = str(data.get("text") or "").strip()[:2000]
    if not text:
        return jsonify({"error": "text is required"}), 400
    mood = 10.0 if is_crisis(text) else score_text_mood(text)
    return _save(user, "text", mood, data, text=text)
