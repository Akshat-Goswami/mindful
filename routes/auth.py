"""
routes/auth.py — Login, Signup, Logout
"""

from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User

auth_bp = Blueprint('auth', __name__)

ROLES = ['Student', 'Professional', 'In Therapy']


@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')
        role     = request.form.get('role', 'Student')

        # ── Validation ─────────────────────────────────────────────────────────
        errors = []
        if not name or len(name) < 2:
            errors.append('Name must be at least 2 characters.')
        if not email or '@' not in email:
            errors.append('Please enter a valid email.')
        if len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != confirm:
            errors.append('Passwords do not match.')
        if role not in ROLES:
            errors.append('Invalid role selected.')
        if User.query.filter_by(email=email).first():
            errors.append('An account with this email already exists.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('signup.html', roles=ROLES, form_data=request.form)

        # ── Create user ────────────────────────────────────────────────────────
        user = User(name=name, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash(f'Welcome to Mindful, {name}! 🌿', 'success')
        return redirect(url_for('main.dashboard'))

    return render_template('signup.html', roles=ROLES, form_data={})


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash('Invalid email or password.', 'error')
            return render_template('login.html', form_data=request.form)

        login_user(user, remember=bool(remember))
        next_page = request.args.get('next')
        flash(f'Welcome back, {user.name}! 🌿', 'success')
        return redirect(next_page or url_for('main.dashboard'))

    return render_template('login.html', form_data={})


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out. Take care! 💙', 'info')
    return redirect(url_for('auth.login'))
