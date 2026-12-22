import os
import re
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token, jwt_required,
    get_jwt_identity, get_jwt,
)
from extensions import db
from models import User, PasswordResetToken

auth_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# In-memory blocklist for logged-out tokens (fine for a single-process MVP;
# swap for Redis in production).
REVOKED_JTI = set()


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    role = data.get("role", "student")
    consent = bool(data.get("privacy_consent", False))

    if not name or not email or not password:
        return jsonify({"error": "name, email and password are required"}), 400
    if "<" in name + email or ">" in name + email:
        return jsonify({"error": "name and email cannot contain < or >"}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"error": "invalid email address"}), 400
    if len(password) < 8:
        return jsonify({"error": "password must be at least 8 characters"}), 400
    if not consent:
        return jsonify({"error": "privacy consent is required to create an account"}), 400
    if role not in ("student", "psychologist"):
        role = "student"
    if role == "psychologist" and os.environ.get("ALLOW_PSYCHOLOGIST_SIGNUP") != "1":
        return jsonify({"error": "psychologist sign-up is closed. Ask the site owner."}), 403

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "an account with this email already exists"}), 409

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity=user.id, additional_claims={"role": user.role})
    refresh_token = create_refresh_token(identity=user.id, additional_claims={"role": user.role})

    return jsonify({
        "message": "account created",
        "user": user.to_public_dict(),
        "access_token": access_token,
        "refresh_token": refresh_token,
    }), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "invalid email or password"}), 401

    access_token = create_access_token(identity=user.id, additional_claims={"role": user.role})
    refresh_token = create_refresh_token(identity=user.id, additional_claims={"role": user.role})

    return jsonify({
        "message": "login successful",
        "user": user.to_public_dict(),
        "access_token": access_token,
        "refresh_token": refresh_token,
    })


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    claims = get_jwt()
    new_access_token = create_access_token(identity=identity, additional_claims={"role": claims.get("role")})
    return jsonify({"access_token": new_access_token})


@auth_bp.post("/logout")
@jwt_required()
def logout():
    jti = get_jwt()["jti"]
    REVOKED_JTI.add(jti)
    return jsonify({"message": "logged out"})


@auth_bp.post("/forgot-password")
def forgot_password():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    user = User.query.filter_by(email=email).first()

    # Same reply whether or not the email exists, so accounts are not revealed.
    message = {"message": "Password reset by email is not set up yet. Please contact the site owner."}
    # The token is shown only for local testing. Never enable this on a public site.
    show_token = os.environ.get("ALLOW_DEV_RESET") == "1" and not os.environ.get("VERCEL")
    if user and show_token:
        reset = PasswordResetToken(user_id=user.id)
        db.session.add(reset)
        db.session.commit()
        message["dev_reset_token"] = reset.token
    return jsonify(message)


@auth_bp.post("/reset-password")
def reset_password():
    data = request.get_json(silent=True) or {}
    token = data.get("token")
    new_password = data.get("password") or ""

    if not token or len(new_password) < 8:
        return jsonify({"error": "token and a password of at least 8 characters are required"}), 400

    reset = PasswordResetToken.query.filter_by(token=token, used=False).first()
    if not reset or reset.expires_at < datetime.utcnow():
        return jsonify({"error": "invalid or expired reset token"}), 400

    user = User.query.get(reset.user_id)
    user.set_password(new_password)
    reset.used = True
    db.session.commit()

    return jsonify({"message": "password updated successfully"})


@auth_bp.get("/me")
@jwt_required()
def me():
    user = User.query.get(get_jwt_identity())
    if not user:
        return jsonify({"error": "user not found"}), 404
    return jsonify({"user": user.to_public_dict()})
