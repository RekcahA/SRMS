from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from extensions import db
from models import User, Position, Application, ApplicationStatus, Role

company_bp = Blueprint('company', __name__)

def company_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != Role.COMPANY:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

@company_bp.route('/company/dashboard')
@login_required
@company_required
def dashboard():
    # 1. My Positions
    my_positions = Position.query.filter_by(company_id=current_user.id).all()

    # 2. Incoming Applications (for my positions)
    # Join Position table to filter by current company
    applications = Application.query.join(Position).filter(
        Position.company_id == current_user.id,
        Application.status.in_([ApplicationStatus.SENT_TO_COMPANY, ApplicationStatus.ACCEPTED, ApplicationStatus.REJECTED])
    ).all()

    return render_template('dashboard_company.html', positions=my_positions, applications=applications)

@company_bp.route('/company/position/new', methods=['GET', 'POST'])
@login_required
@company_required
def new_position():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        requirements = request.form.get('requirements')

        position = Position(
            title=title,
            description=description,
            requirements=requirements,
            company_id=current_user.id
        )
        db.session.add(position)
        db.session.commit()
        flash('Position created successfully.', 'success')
        return redirect(url_for('company.dashboard'))

    return render_template('position_new.html')

@company_bp.route('/company/application/process/<int:id>', methods=['POST'])
@login_required
@company_required
def process_application(id):
    application = Application.query.get_or_404(id)
    # Ensure this application belongs to this company
    if application.position.company_id != current_user.id:
        abort(403)

    action = request.form.get('action')

    if action == 'accept':
        application.status = ApplicationStatus.ACCEPTED
        flash('Applicant accepted! Contact info revealed.', 'success')
    elif action == 'reject':
        application.status = ApplicationStatus.REJECTED
        flash('Applicant rejected.', 'success')

    db.session.commit()
    return redirect(url_for('company.dashboard'))
