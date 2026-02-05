import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from extensions import db
from models import User, Student, Role

auth_bp = Blueprint('auth', __name__)

def check_education_service(student_id):
    """
    Mock External Service.
    Returns number of passed credits.
    Logic: If student_id starts with 'fail', return 60. Else 100.
    """
    if student_id.startswith('fail'):
        return 60
    return 100

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):
            if login_user(user):
                flash('Logged in successfully.', 'success')

                # Redirect based on role
                if user.role == Role.STUDENT:
                    return redirect(url_for('student.dashboard'))
                elif user.role == Role.SUPERVISOR:
                    return redirect(url_for('supervisor.dashboard'))
                elif user.role == Role.COMPANY:
                    return redirect(url_for('company.dashboard'))
                return redirect(url_for('index')) # Fallback
            else:
                flash('Account is pending approval or inactive.', 'error')
                return redirect(url_for('auth.login'))

        flash('Invalid email or password.', 'error')

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out.', 'success')
    return redirect(url_for('auth.login'))

@auth_bp.route('/register/student', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        student_id = request.form.get('student_id')
        major = request.form.get('major')

        # 1. Check if user exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('auth.register_student'))

        # 2. Mock Education Service Check
        credits = check_education_service(student_id)
        if credits < 80:
            flash(f'Registration Rejected. You only have {credits} passed credits (Min 80 required).', 'error')
            return redirect(url_for('auth.register_student'))

        # 3. Handle Resume Upload
        resume_file = request.files.get('resume')
        resume_path = ''
        if resume_file:
            filename = secure_filename(resume_file.filename)
            upload_folder = os.path.join(current_app.root_path, 'static/uploads/resumes')
            os.makedirs(upload_folder, exist_ok=True)
            resume_path = os.path.join('uploads/resumes', filename)
            resume_file.save(os.path.join(upload_folder, filename))

        # 4. Create Student
        hashed_pw = generate_password_hash(password)
        new_student = Student(
            email=email,
            password_hash=hashed_pw,
            name=name,
            role=Role.STUDENT,
            student_id=student_id,
            major=major,
            credits=credits,
            resume_path=resume_path,
            is_active=False # Requires Supervisor Approval
        )

        db.session.add(new_student)
        db.session.commit()

        flash('Registration successful! Waiting for Supervisor approval.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')
