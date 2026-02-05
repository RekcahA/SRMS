import unittest
from app import app
from extensions import db
from models import User, Student, Supervisor, CompanyManager, Position, Application, Role, ApplicationStatus
from werkzeug.security import generate_password_hash

class TestWorkflow(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app = app.test_client()
        self.ctx = app.app_context()
        self.ctx.push()
        db.create_all()

        # Seed basic users
        self.supervisor = Supervisor(
            email='sup@test.com',
            password_hash=generate_password_hash('pass'),
            name='Sup',
            role=Role.SUPERVISOR,
            department='CS'
        )
        self.company = CompanyManager(
            email='comp@test.com',
            password_hash=generate_password_hash('pass'),
            name='Comp',
            role=Role.COMPANY,
            company_name='TestCorp'
        )
        db.session.add(self.supervisor)
        db.session.add(self.company)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def login(self, email, password):
        return self.app.post('/login', data=dict(
            email=email,
            password=password
        ), follow_redirects=True)

    def test_full_flow(self):
        # 1. Student Registration (Fail due to credits)
        resp = self.app.post('/register/student', data=dict(
            name='Fail Student',
            email='fail@student.com',
            password='pass',
            student_id='fail123', # triggers mock check failure
            major='CS'
        ), follow_redirects=True)
        self.assertIn(b'Registration Rejected', resp.data)

        # 2. Student Registration (Success)
        resp = self.app.post('/register/student', data=dict(
            name='Good Student',
            email='good@student.com',
            password='pass',
            student_id='1234',
            major='CS'
        ), follow_redirects=True)
        self.assertIn(b'Registration successful', resp.data)

        student = Student.query.filter_by(email='good@student.com').first()
        self.assertFalse(student.is_active)

        # 2.5 Try to login as inactive student (Should fail gracefully)
        resp = self.login('good@student.com', 'pass')
        self.assertIn(b'Account is pending approval', resp.data)

        # 3. Supervisor Approves Student
        self.login('sup@test.com', 'pass')
        resp = self.app.get(f'/supervisor/student/approve/{student.id}', follow_redirects=True)
        self.assertIn(b'approved and activated', resp.data)

        student = Student.query.get(student.id)
        self.assertTrue(student.is_active)

        # 4. Company Creates Position
        self.login('comp@test.com', 'pass')
        resp = self.app.post('/company/position/new', data=dict(
            title='Python Intern',
            description='Code python',
            requirements='Know python'
        ), follow_redirects=True)
        self.assertIn(b'Position created', resp.data)
        position = Position.query.first()

        # 5. Student Applies
        self.login('good@student.com', 'pass')
        resp = self.app.post(f'/student/apply/{position.id}', follow_redirects=True)
        self.assertIn(b'Application submitted', resp.data)

        app_record = Application.query.first()
        self.assertEqual(app_record.status, ApplicationStatus.PENDING_SUPERVISOR)

        # 6. Supervisor Forwards to Company
        self.login('sup@test.com', 'pass')
        resp = self.app.post(f'/supervisor/application/process/{app_record.id}', data=dict(
            action='approve',
            comment='Good candidate'
        ), follow_redirects=True)
        self.assertIn(b'Application forwarded', resp.data)

        app_record = Application.query.get(app_record.id)
        self.assertEqual(app_record.status, ApplicationStatus.SENT_TO_COMPANY)

        # 7. Company Accepts
        self.login('comp@test.com', 'pass')
        # Check if masked first? (Hard to check HTML content strictly, but status check works)
        resp = self.app.post(f'/company/application/process/{app_record.id}', data=dict(
            action='accept'
        ), follow_redirects=True)
        self.assertIn(b'Applicant accepted', resp.data)

        app_record = Application.query.get(app_record.id)
        self.assertEqual(app_record.status, ApplicationStatus.ACCEPTED)

if __name__ == '__main__':
    unittest.main()
