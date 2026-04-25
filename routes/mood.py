"""
routes/mood.py — Mood check-in and submission
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, MoodEntry, MOOD_SCORES
from ai_service import analyze_mood_entry

mood_bp = Blueprint('mood', __name__)

VALID_MOODS = list(MOOD_SCORES.keys())


@mood_bp.route('/checkin')
@login_required
def checkin():
    return render_template('checkin.html', moods=VALID_MOODS)


@mood_bp.route('/checkin/submit', methods=['POST'])
@login_required
def submit_checkin():
    """Handle mood check-in form submission (AJAX + regular POST)."""
    data    = request.get_json() if request.is_json else request.form
    mood    = data.get('mood', '').strip()
    journal = data.get('journal', '').strip()

    # ── Validation ─────────────────────────────────────────────────────────────
    if mood not in VALID_MOODS:
        if request.is_json:
            return jsonify({'error': 'Invalid mood selected.'}), 400
        flash('Please select a valid mood.', 'error')
        return redirect(url_for('mood.checkin'))

    # ── AI Analysis ────────────────────────────────────────────────────────────
    analysis = analyze_mood_entry(mood, journal)

    # ── Save to DB ─────────────────────────────────────────────────────────────
    entry = MoodEntry(
        user_id           = current_user.id,
        mood              = mood,
        mood_score        = MOOD_SCORES[mood],
        journal           = journal,
        detected_emotions = analysis['detected_emotions'],
        suggestion        = analysis['suggestion'],
        stress_level      = analysis['stress_level'],
    )
    db.session.add(entry)
    db.session.commit()

    if request.is_json:
        return jsonify({
            'success': True,
            'entry_id': entry.id,
            'mood': mood,
            'detected_emotions': analysis['detected_emotions'],
            'suggestion': analysis['suggestion'],
            'stress_level': analysis['stress_level'],
        })

    return redirect(url_for('chat.chat_page',
                            mood=mood,
                            entry_id=entry.id))
