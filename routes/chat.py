"""
routes/chat.py — Multi-turn AI chat with Gemini
"""

from flask import Blueprint, render_template, request, jsonify, session
from flask_login import login_required, current_user
from models import db, ChatMessage, MoodEntry
from ai_service import chat_with_gemini
import uuid

chat_bp = Blueprint('chat', __name__)


def _get_or_create_session() -> str:
    """Return the active chat session ID, creating one if needed."""
    if 'chat_session_id' not in session:
        session['chat_session_id'] = str(uuid.uuid4())
    return session['chat_session_id']


def _load_history(session_id: str) -> list:
    """Load all messages for this session from DB."""
    msgs = (ChatMessage.query
            .filter_by(user_id=current_user.id, session_id=session_id)
            .order_by(ChatMessage.created_at.asc())
            .all())
    return [m.to_dict() for m in msgs]


@chat_bp.route('/chat')
@login_required
def chat_page():
    """Render chat page. Optionally start with mood context."""
    mood     = request.args.get('mood')
    entry_id = request.args.get('entry_id')

    # Start a fresh session when arriving from check-in
    if mood:
        session['chat_session_id'] = str(uuid.uuid4())
        session['chat_mood']    = mood
        session['chat_entry_id'] = entry_id

    session_id = _get_or_create_session()
    history    = _load_history(session_id)

    return render_template('chat.html',
                           history=history,
                           current_mood=mood or session.get('chat_mood'),
                           session_id=session_id)


@chat_bp.route('/chat/send', methods=['POST'])
@login_required
def send_message():
    """Handle user message — send to Gemini and return AI reply."""
    body    = request.get_json()
    message = (body or {}).get('message', '').strip()

    if not message:
        return jsonify({'error': 'Message cannot be empty.'}), 400
    if len(message) > 2000:
        return jsonify({'error': 'Message too long.'}), 400

    session_id = _get_or_create_session()
    mood       = session.get('chat_mood')
    entry_id   = session.get('chat_entry_id')

    # Load journal from mood entry if it exists (for first-turn context)
    journal = ''
    if entry_id:
        entry = MoodEntry.query.get(entry_id)
        if entry and entry.user_id == current_user.id:
            journal = entry.journal or ''

    # Load full history for multi-turn context
    history = _load_history(session_id)

    # ── Save user message ──────────────────────────────────────────────────────
    user_msg = ChatMessage(
        user_id    = current_user.id,
        session_id = session_id,
        role       = 'user',
        content    = message,
    )
    db.session.add(user_msg)
    db.session.commit()

    # ── Get AI response ────────────────────────────────────────────────────────
    is_first_turn = len(history) == 0
    ai_text = chat_with_gemini(
        user_message = message,
        history      = history,
        mood         = mood if is_first_turn else None,
        journal      = journal if is_first_turn else None,
    )

    # ── Save AI response ───────────────────────────────────────────────────────
    ai_msg = ChatMessage(
        user_id    = current_user.id,
        session_id = session_id,
        role       = 'assistant',
        content    = ai_text,
    )
    db.session.add(ai_msg)
    db.session.commit()

    return jsonify({
        'reply': ai_text,
        'time':  ai_msg.created_at.strftime('%I:%M %p'),
    })


@chat_bp.route('/chat/new', methods=['POST'])
@login_required
def new_chat():
    """Start a completely fresh conversation session."""
    session.pop('chat_session_id', None)
    session.pop('chat_mood', None)
    session.pop('chat_entry_id', None)
    return jsonify({'success': True})
