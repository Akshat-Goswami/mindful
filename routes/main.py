"""
routes/main.py — Dashboard, History, Breathing pages
"""

from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from models import db, MoodEntry, MOOD_SCORES
from sqlalchemy import func
from datetime import datetime, timedelta
import json

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
@main_bp.route('/dashboard')
@login_required
def dashboard():
    # Last 7 mood entries for recent activity
    recent_entries = (MoodEntry.query
                      .filter_by(user_id=current_user.id)
                      .order_by(MoodEntry.created_at.desc())
                      .limit(5).all())

    # Overall stats
    all_entries = MoodEntry.query.filter_by(user_id=current_user.id).all()
    avg_score = round(sum(e.mood_score for e in all_entries) / len(all_entries), 1) if all_entries else 0

    # Mood distribution
    mood_counts = {}
    for e in all_entries:
        mood_counts[e.mood] = mood_counts.get(e.mood, 0) + 1

    # Last 14 days trend
    trend_data = _get_trend_data(current_user.id, days=14)

    return render_template('dashboard.html',
                           recent_entries=recent_entries,
                           avg_score=avg_score,
                           total_entries=len(all_entries),
                           mood_counts=json.dumps(mood_counts),
                           trend_data=json.dumps(trend_data))


@main_bp.route('/history')
@login_required
def history():
    entries = (MoodEntry.query
               .filter_by(user_id=current_user.id)
               .order_by(MoodEntry.created_at.desc())
               .all())
    return render_template('history.html', entries=entries)


@main_bp.route('/breathing')
@login_required
def breathing():
    return render_template('breathing.html')


@main_bp.route('/api/mood-trend')
@login_required
def mood_trend_api():
    """Return last 30 days of mood trend as JSON for Chart.js."""
    data = _get_trend_data(current_user.id, days=30)
    return jsonify(data)


def _get_trend_data(user_id: int, days: int = 14) -> dict:
    """Build date-label + score arrays for the last N days."""
    since = datetime.utcnow() - timedelta(days=days)
    entries = (MoodEntry.query
               .filter(MoodEntry.user_id == user_id,
                       MoodEntry.created_at >= since)
               .order_by(MoodEntry.created_at.asc())
               .all())

    labels = []
    scores = []
    for e in entries:
        labels.append(e.created_at.strftime('%b %d'))
        scores.append(e.mood_score)

    return {'labels': labels, 'scores': scores}
