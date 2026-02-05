from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from extensions import db
from models import Position, Application, ApplicationStatus, Role

student_bp = Blueprint('student', __name__)

def student_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != Role.STUDENT:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

@student_bp.route('/student/dashboard')
@login_required
@student_required
def dashboard():
    # 1. Available Positions
    positions = Position.query.all()

    # 2. My Applications
    my_applications = Application.query.filter_by(student_id=current_user.id).all()

    return render_template('dashboard_student.html', positions=positions, my_applications=my_applications)

@student_bp.route('/student/apply/<int:position_id>', methods=['POST'])
@login_required
@student_required
def apply(position_id):
    # Logic: Check if Student has an Active (Accepted) Position
    existing_accepted = Application.query.filter_by(student_id=current_user.id, status=ApplicationStatus.ACCEPTED).first()
    if existing_accepted:
        flash('Error: You already have an active internship position.', 'error')
        return redirect(url_for('student.dashboard'))

    # Check if already applied to this specific position
    existing_app = Application.query.filter_by(student_id=current_user.id, position_id=position_id).first()
    if existing_app:
        flash('You have already applied to this position.', 'error')
        return redirect(url_for('student.dashboard'))

    # Create Application
    new_app = Application(
        student_id=current_user.id,
        position_id=position_id,
        status=ApplicationStatus.PENDING_SUPERVISOR
    )
    db.session.add(new_app)
    db.session.commit()

    flash('Application submitted successfully! Waiting for Supervisor review.', 'success')
    return redirect(url_for('student.dashboard'))
