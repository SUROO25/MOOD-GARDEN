from flask import Blueprint, jsonify

from app.utils.ai_responses import generate_reply
from app.utils.common import current_user_required, json_body
from extensions import db
from models import ChatMessage

chat_bp = Blueprint("chat", __name__)


@chat_bp.get("/history")
@current_user_required()
def history(user):
    messages = ChatMessage.query.filter_by(user_id=user.id).order_by(ChatMessage.id.desc()).limit(100).all()
    return jsonify({"messages": [m.to_dict() for m in reversed(messages)]})


@chat_bp.post("/message")
@current_user_required()
def message(user):
    text = str(json_body().get("message") or "").strip()[:2000]
    if not text:
        return jsonify({"error": "message is required"}), 400
    reply = ChatMessage(user_id=user.id, sender="ai", message=generate_reply(text))
    db.session.add(ChatMessage(user_id=user.id, sender="user", message=text))
    db.session.flush()
    db.session.add(reply)
    db.session.commit()
    return jsonify({"reply": reply.to_dict()})
