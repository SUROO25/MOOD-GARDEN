import uuid
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


def gen_uuid():
    return str(uuid.uuid4())


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.String(36), primary_key=True, default=gen_uuid)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # student | psychologist
    email_verified = db.Column(db.Boolean, default=False)
    share_with_psychologist = db.Column(db.Boolean, default=False)  # consent flag
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    checkins = db.relationship("CheckIn", backref="user", lazy=True, cascade="all, delete-orphan")
    wellness_logs = db.relationship("WellnessLog", backref="user", lazy=True, cascade="all, delete-orphan")
    chat_messages = db.relationship("ChatMessage", backref="user", lazy=True, cascade="all, delete-orphan")
    activity_completions = db.relationship("ActivityCompletion", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def to_public_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "email_verified": self.email_verified,
            "share_with_psychologist": self.share_with_psychologist,
            "created_at": self.created_at.isoformat(),
            "program_day": self.program_day(),
        }

    def program_day(self):
        """Which day of the 60-day wellness program the student is on."""
        delta = (datetime.utcnow() - self.created_at).days + 1
        return min(max(delta, 1), 60)


class CheckIn(db.Model):
    __tablename__ = "checkins"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # emoji | text | voice
    emoji = db.Column(db.String(10))
    text = db.Column(db.Text)
    mood_score = db.Column(db.Float, nullable=False)  # 0-100, higher = better mood
    sleep_hours = db.Column(db.Float)
    screen_time_hours = db.Column(db.Float)
    activity_minutes = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "type": self.type,
            "emoji": self.emoji,
            "text": self.text,
            "mood_score": self.mood_score,
            "sleep_hours": self.sleep_hours,
            "screen_time_hours": self.screen_time_hours,
            "activity_minutes": self.activity_minutes,
            "timestamp": self.timestamp.isoformat(),
        }


class WellnessLog(db.Model):
    __tablename__ = "wellness_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    stress_level = db.Column(db.Float, nullable=False)      # 0-100
    wellness_score = db.Column(db.Float, nullable=False)    # 0-100
    sleep_score = db.Column(db.Float)
    screen_score = db.Column(db.Float)
    activity_score = db.Column(db.Float)
    mood_score = db.Column(db.Float)
    category = db.Column(db.String(20))  # Low | Moderate | High | Severe
    mood_trend = db.Column(db.String(20))  # Improving | Stable | Declining
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "stress_level": self.stress_level,
            "wellness_score": self.wellness_score,
            "sleep_score": self.sleep_score,
            "screen_score": self.screen_score,
            "activity_score": self.activity_score,
            "mood_score": self.mood_score,
            "category": self.category,
            "mood_trend": self.mood_trend,
            "timestamp": self.timestamp.isoformat(),
        }


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    sender = db.Column(db.String(10), nullable=False)  # user | ai
    message = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {"id": self.id, "sender": self.sender, "message": self.message, "timestamp": self.timestamp.isoformat()}


class ActivityCompletion(db.Model):
    __tablename__ = "activity_completions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    day_number = db.Column(db.Integer, nullable=False)
    activity_name = db.Column(db.String(120), nullable=False)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "day_number": self.day_number,
            "activity_name": self.activity_name,
            "completed_at": self.completed_at.isoformat(),
        }


class PasswordResetToken(db.Model):
    __tablename__ = "password_reset_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    token = db.Column(db.String(64), unique=True, nullable=False, default=gen_uuid)
    expires_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.utcnow() + timedelta(hours=1))
    used = db.Column(db.Boolean, default=False)
