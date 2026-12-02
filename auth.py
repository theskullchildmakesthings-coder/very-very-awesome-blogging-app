import secrets
from datetime import datetime, timedelta

from flask import (
    Flask, flash, Blueprint, 
    request, redirect, jsonify, 
    make_response, url_for, render_template
)
import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import (
    login_required, login_user, logout_user, current_user
)

from . import db
from . models import Users

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/login')
def login():
    return render_template('auth/login.html')

@bp.route('/login', methods=['POST'])
def login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    remember = True if request.form.get('remember') else False
  
    user = db.session.query(Users).filter_by(email=email).first()

    if not user:
        flash("User doesn't exist")
        return redirect(url_for('auth.login'))
    if not check_password_hash(user.password, password):
        flash('check login details')
        return redirect(url_for('auth.login'))
    
    login_user(user, remember=remember)
    return redirect(url_for('blog.profile'))

@bp.route('/signup')
def signup():
    return render_template('auth/signup.html')

@bp.route('/signup', methods=['POST'])
def signup_post():
    email = request.form.get('email')
    username = request.form.get('username')
    password = request.form.get('password')

    user = db.session.query(Users).filter_by(email=email).first()

    if user:
        flash('User already exists')
        return redirect(url_for('auth.signup'))
    else:
        new_user = Users(email=email, username=username, password=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()

    return redirect(url_for('auth.login'))

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

#@bp.route('/forgot-password')
#def forgot_password():
#    return render_template('auth/forgot_password.html')
#
#@bp.route('/forgot-password', methods=['POST'])
#def forgot_password_post():
#    email = request.form.get('email')
#    user = db.session.query(Users).filter_by(email=email).first()
#
#    if user:
#        user.reset_token = secrets.token_urlsafe(32)
#        user.reset_token_expires = datetime.now(datetime.timezone.utc) + timedelta(hours=1)
#        db.session.commit()
#    return redirect(url_for('auth.login'))
#@bp.route('/reset-password/<token>')
#def reset_password(token):
#    user = db.session.query(Users).filter_by(reset_token=token).first()