from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        data = request.json
        email = data.get('email')
        password = data.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user, remember=True)
            return jsonify({'success': True, 'username': user.username, 'role': user.role})
        return jsonify({'success': False, 'message': 'Invalid email or password'})
    return render_template('login.html')

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        data = request.json
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'patient')
        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Email already exists'})
        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': 'Username already taken'})
        hashed = generate_password_hash(password)
        user = User(username=username, email=email, password=hashed, role=role)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return jsonify({'success': True, 'username': username, 'role': role})
    return render_template('register.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return jsonify({'success': True})

@auth.route('/current_user_info')
def current_user_info():
    if current_user.is_authenticated:
        return jsonify({
            'logged_in': True,
            'username': current_user.username,
            'email': current_user.email,
            'role': current_user.role
        })
    return jsonify({'logged_in': False})