from extensions import db, login_manager
from flask_login import UserMixin
import enum

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Role(enum.Enum):
    STUDENT = 'student'
    SUPERVISOR = 'supervisor'
    COMPANY = 'company'

class ApplicationStatus(enum.Enum):
    PENDING_SUPERVISOR = 'Pending Supervisor'
    SENT_TO_COMPANY = 'Sent to Company'
    ACCEPTED = 'Accepted'
    REJECTED = 'Rejected'

class User(UserMixin, db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.Enum(Role), nullable=False)
    name = db.Column(db.String(100), nullable=False)

    # Polymorphic config
    type = db.Column(db.String(50))
    __mapper_args__ = {
        'polymorphic_identity': 'user',
        'polymorphic_on': type
    }

class Student(User):
    __tablename__ = 'student'
    id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=True) # University ID
    major = db.Column(db.String(100))
    credits = db.Column(db.Integer, default=0)
    resume_path = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=False)

    applications = db.relationship('Application', backref='student', lazy=True)

    __mapper_args__ = {
        'polymorphic_identity': 'student',
    }

class Supervisor(User):
    __tablename__ = 'supervisor'
    id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    department = db.Column(db.String(100))

    __mapper_args__ = {
        'polymorphic_identity': 'supervisor',
    }

class CompanyManager(User):
    __tablename__ = 'company_manager'
    id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    company_name = db.Column(db.String(100))

    positions = db.relationship('Position', backref='company', lazy=True)

    __mapper_args__ = {
        'polymorphic_identity': 'company',
    }

class Position(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    requirements = db.Column(db.Text)
    company_id = db.Column(db.Integer, db.ForeignKey('company_manager.id'), nullable=False)

    applications = db.relationship('Application', backref='position', lazy=True)

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.Enum(ApplicationStatus), default=ApplicationStatus.PENDING_SUPERVISOR)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    position_id = db.Column(db.Integer, db.ForeignKey('position.id'), nullable=False)
    supervisor_comment = db.Column(db.Text)
