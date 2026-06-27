import datetime
import random
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from railway_x.models import db, User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

def generate_otp():
    return "".join([str(random.randint(0, 9)) for _ in range(6)])

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('auth/register.html')
            
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('auth/register.html')
            
        # Check if user exists
        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash('Username or email already registered.', 'error')
            return render_template('auth/register.html')
            
        otp = generate_otp()
        expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
        
        user = User(
            username=username,
            email=email,
            otp_code=otp,
            otp_expiry=expiry,
            is_verified=False
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Log to console and flash for ease of testing
        print(f"\n[SECURITY] OTP generated for {username}: {otp}\n")
        flash(f'Registration successful! Check console or use this simulated OTP to verify: {otp}', 'info')
        
        return redirect(url_for('auth.verify_otp', user_id=user.id))
        
    return render_template('auth/register.html')

@auth_bp.route('/verify-otp/<int:user_id>', methods=['GET', 'POST'])
def verify_otp(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_verified:
        flash('Account already verified.', 'info')
        return redirect(url_for('auth.login'))
        
    if request.method == 'POST':
        entered_code = request.form.get('otp')
        
        if not entered_code:
            flash('Please enter the OTP.', 'error')
            return render_template('auth/verify_otp.html', user_id=user_id)
            
        if user.otp_expiry < datetime.datetime.utcnow():
            # Generate new OTP
            user.otp_code = generate_otp()
            user.otp_expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
            db.session.commit()
            print(f"\n[SECURITY] New OTP generated for {user.username}: {user.otp_code}\n")
            flash(f'OTP expired. A new code has been simulated: {user.otp_code}', 'warning')
            return render_template('auth/verify_otp.html', user_id=user_id)
            
        if user.otp_code == entered_code:
            user.is_verified = True
            user.otp_code = None
            user.otp_expiry = None
            db.session.commit()
            flash('Email successfully verified! You can now log in.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Invalid OTP code. Please try again.', 'error')
            
    return render_template('auth/verify_otp.html', user_id=user_id)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash('Invalid email or password.', 'error')
            return render_template('auth/login.html')
            
        if not user.is_verified:
            # Re-generate OTP
            otp = generate_otp()
            user.otp_code = otp
            user.otp_expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
            db.session.commit()
            print(f"\n[SECURITY] Simulated OTP: {otp}\n")
            flash(f'Please verify your email. Simulated OTP code: {otp}', 'info')
            return redirect(url_for('auth.verify_otp', user_id=user.id))
            
        login_user(user)
        flash('Welcome back to RailWayX!', 'success')
        
        # Check next redirect
        next_page = request.args.get('next')
        return redirect(next_page or url_for('dashboard.index'))
        
    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        
        if user:
            otp = generate_otp()
            user.otp_code = otp
            user.otp_expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
            db.session.commit()
            print(f"\n[SECURITY] Password reset OTP for {user.username}: {otp}\n")
            flash(f'Verification code generated! Simulated reset OTP: {otp}', 'info')
            return redirect(url_for('auth.reset_password', user_id=user.id))
        else:
            flash('Email address not registered.', 'error')
            
    return render_template('auth/forgot_password.html')

@auth_bp.route('/reset-password/<int:user_id>', methods=['GET', 'POST'])
def reset_password(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        otp = request.form.get('otp')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not otp or not password:
            flash('All fields are required.', 'error')
            return render_template('auth/reset_password.html', user_id=user_id)
            
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('auth/reset_password.html', user_id=user_id)
            
        if user.otp_code != otp or user.otp_expiry < datetime.datetime.utcnow():
            flash('Invalid or expired OTP code.', 'error')
            return render_template('auth/reset_password.html', user_id=user_id)
            
        user.set_password(password)
        user.otp_code = None
        user.otp_expiry = None
        db.session.commit()
        flash('Password successfully reset! You can now log in.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/reset_password.html', user_id=user_id)
