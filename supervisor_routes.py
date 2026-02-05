from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from extensions import db
from models import User, Student, Application, ApplicationStatus, Role

supervisor_bp = Blueprint('supervisor', __name__)

def supervisor_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != Role.SUPERVISOR:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

@supervisor_bp.route('/supervisor/dashboard')
@login_required
@supervisor_required
def dashboard():
    # 1. Pending Students (Inactive)
    pending_students = Student.query.filter_by(is_active=False).all()

    # 2. Pending Applications
    pending_applications = Application.query.filter_by(status=ApplicationStatus.PENDING_SUPERVISOR).all()

    return render_template('dashboard_supervisor.html',
                           pending_students=pending_students,
                           pending_applications=pending_applications)

@supervisor_bp.route('/supervisor/student/approve/<int:id>')
@login_required
@supervisor_required
def approve_student(id):
    student = Student.query.get_or_404(id)
    student.is_active = True
    db.session.commit()
    flash(f'Student {student.name} approved and activated.', 'success')
    return redirect(url_for('supervisor.dashboard'))

@supervisor_bp.route('/supervisor/student/reject/<int:id>')
@login_required
@supervisor_required
def reject_student(id):
    student = Student.query.get_or_404(id)
    # For now, we just delete the user so they can try again or stay rejected.
    # In a real system we might have a separate status.
    db.session.delete(student)
    db.session.commit()
    flash(f'Student {student.name} registration rejected.', 'success')
    return redirect(url_for('supervisor.dashboard'))

@supervisor_bp.route('/supervisor/application/process/<int:id>', methods=['POST'])
@login_required
@supervisor_required
def process_application(id):
    application = Application.query.get_or_404(id)
    action = request.form.get('action') # 'approve' or 'reject'
    comment = request.form.get('comment')

    if action == 'approve':
        application.status = ApplicationStatus.SENT_TO_COMPANY
        application.supervisor_comment = comment
        flash('Application forwarded to company.', 'success')
    elif action == 'reject':
        application.status = ApplicationStatus.REJECTED
        application.supervisor_comment = comment
        flash('Application rejected.', 'success')

    db.session.commit()
    return redirect(url_for('supervisor.dashboard'))
