from flask import Blueprint, jsonify

from app.utils.common import current_user_required, json_body
from extensions import db
from models import PasswordResetToken

profile_bp = Blueprint("profile", __name__)


@profile_bp.get("")
@current_user_required()
def get_profile(user):
    return jsonify({"user": user.to_public_dict()})


@profile_bp.put("")
@current_user_required()
def update_profile(user):
    name = str(json_body().get("name") or "").strip()
    if not name or len(name) > 120 or "<" in name or ">" in name:
        return jsonify({"error": "enter a valid name"}), 400
    user.name = name
    db.session.commit()
    return jsonify({"user": user.to_public_dict()})


@profile_bp.put("/consent")
@current_user_required("student")
def consent(user):
    user.share_with_psychologist = json_body().get("share_with_psychologist") is True
    db.session.commit()
    return jsonify({"user": user.to_public_dict()})


@profile_bp.put("/password")
@current_user_required()
def password(user):
    data = json_body()
    if not user.check_password(str(data.get("current_password") or "")):
        return jsonify({"error": "current password is incorrect"}), 400
    new_password = str(data.get("new_password") or "")
    if len(new_password) < 8:
        return jsonify({"error": "password must be at least 8 characters"}), 400
    user.set_password(new_password)
    db.session.commit()
    return jsonify({"message": "password updated"})


@profile_bp.delete("")
@current_user_required()
def delete_account(user):
    PasswordResetToken.query.filter_by(user_id=user.id).delete()
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "account deleted"})
