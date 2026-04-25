"""
Mindful - Mental Health Companion App
Main application entry point
"""

from flask import Flask
from flask_login import LoginManager
from models import db, User
import os

def create_app():
    app = Flask(__name__)

    # ── Configuration ──────────────────────────────────────────────────────────
    app.config['SECRET_KEY'] = 'mindful-secret-key-change-in-production-2024'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mindful.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # ── Database ───────────────────────────────────────────────────────────────
    db.init_app(app)

    # ── Login Manager ──────────────────────────────────────────────────────────
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access Mindful.'
    login_manager.login_message_category = 'info'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ── Register Blueprints ────────────────────────────────────────────────────
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.chat import chat_bp
    from routes.mood import mood_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(mood_bp)

    # ── Create Tables ──────────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
