from functools import wraps

from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from extensions import db
from models import User


def current_user_required(role=None):
    """Require a valid token for an existing user, optionally with a given role."""
    def decorator(view):
        @wraps(view)
        @jwt_required()
        def wrapper(*args, **kwargs):
            user = db.session.get(User, get_jwt_identity())
            if not user:
                return jsonify({"error": "user not found"}), 404
            if role and user.role != role:
                return jsonify({"error": "not allowed"}), 403
            return view(user, *args, **kwargs)
        return wrapper
    return decorator


def json_body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}
