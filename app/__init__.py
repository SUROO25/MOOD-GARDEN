import os

from flask import Flask, send_from_directory, jsonify

from config import Config, BASE_DIR
from extensions import db, jwt, cors


def create_app():
    app = Flask(__name__, static_folder=os.path.join(BASE_DIR, "public", "static"), static_url_path="/static")
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    from app.auth.routes import auth_bp, REVOKED_JTI
    from app.checkin.routes import checkin_bp
    from app.dashboard.routes import dashboard_bp
    from app.chat.routes import chat_bp
    from app.activities.routes import activities_bp
    from app.profile.routes import profile_bp
    from app.psychologist.routes import psychologist_bp

    for blueprint, prefix in (
        (auth_bp, "/api/auth"), (checkin_bp, "/api/checkin"), (dashboard_bp, "/api/dashboard"),
        (chat_bp, "/api/chat"), (activities_bp, "/api/activities"), (profile_bp, "/api/profile"),
        (psychologist_bp, "/api/psychologist"),
    ):
        app.register_blueprint(blueprint, url_prefix=prefix)

    @jwt.token_in_blocklist_loader
    def is_revoked(_header, payload):
        return payload["jti"] in REVOKED_JTI

    templates = os.path.join(BASE_DIR, "templates")

    @app.get("/")
    def home():
        return send_from_directory(templates, "index.html")

    @app.get("/<name>.html")
    def page(name):
        return send_from_directory(templates, f"{name}.html")

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "not found"}), 404

    with app.app_context():
        import models  # noqa: F401  (registers the tables)
        db.create_all()

    return app
