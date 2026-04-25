"""
models.py — SQLAlchemy database models for Mindful app
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


# ── MOOD SCORE MAP ─────────────────────────────────────────────────────────────
MOOD_SCORES = {
    'Sad': 1,
    'Anxious': 2,
    'Angry': 2,
    'Tired': 3,
    'Confused': 3,
    'Okay': 5,
    'Peaceful': 7,
    'Happy': 8,
    'Excited': 9,
}

MOOD_EMOJIS = {
    'Sad': '😢',
    'Anxious': '😰',
    'Angry': '😠',
    'Tired': '😴',
    'Confused': '😕',
    'Okay': '😐',
    'Peaceful': '😌',
    'Happy': '😊',
    'Excited': '🤩',
}


# ── USER MODEL ─────────────────────────────────────────────────────────────────
class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role          = db.Column(db.String(50), default='Student')   # Student | Professional | In Therapy
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    mood_entries   = db.relationship('MoodEntry', backref='user', lazy=True, cascade='all, delete-orphan')
    chat_messages  = db.relationship('ChatMessage', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email}>'


# ── MOOD ENTRY MODEL ───────────────────────────────────────────────────────────
class MoodEntry(db.Model):
    __tablename__ = 'mood_entries'

    id              = db.Column(db.Integer, primary_key=True)
    user_id         = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    mood            = db.Column(db.String(50), nullable=False)
    mood_score      = db.Column(db.Integer, nullable=False)
    journal         = db.Column(db.Text, default='')
    ai_response     = db.Column(db.Text, default='')
    detected_emotions = db.Column(db.String(200), default='')
    suggestion      = db.Column(db.Text, default='')
    stress_level    = db.Column(db.String(20), default='')
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def mood_emoji(self):
        return MOOD_EMOJIS.get(self.mood, '😐')

    @property
    def formatted_date(self):
        return self.created_at.strftime('%b %d, %Y at %I:%M %p')

    def to_dict(self):
        return {
            'id': self.id,
            'mood': self.mood,
            'mood_score': self.mood_score,
            'mood_emoji': self.mood_emoji,
            'journal': self.journal,
            'ai_response': self.ai_response,
            'detected_emotions': self.detected_emotions,
            'suggestion': self.suggestion,
            'stress_level': self.stress_level,
            'created_at': self.formatted_date,
        }


# ── CHAT MESSAGE MODEL ─────────────────────────────────────────────────────────
class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    session_id = db.Column(db.String(100), nullable=False)   # groups messages into a conversation
    role       = db.Column(db.String(10), nullable=False)    # 'user' or 'assistant'
    content    = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'role': self.role,
            'content': self.content,
            'created_at': self.created_at.strftime('%I:%M %p'),
        }
