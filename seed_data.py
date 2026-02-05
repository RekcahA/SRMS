from app import app
from extensions import db
from models import Supervisor, CompanyManager, Role
from werkzeug.security import generate_password_hash

def seed():
    with app.app_context():
        # Clear existing data? Maybe better to check if exists.
        if Supervisor.query.first():
            print("Data already exists.")
            return

        # Create Supervisor
        supervisor = Supervisor(
            email='supervisor@uni.edu',
            password_hash=generate_password_hash('password'),
            name='Dr. Smith',
            role=Role.SUPERVISOR,
            department='Computer Science'
        )

        # Create Company
        company = CompanyManager(
            email='manager@techcorp.com',
            password_hash=generate_password_hash('password'),
            name='Alice Manager',
            role=Role.COMPANY,
            company_name='Tech Corp'
        )

        db.session.add(supervisor)
        db.session.add(company)
        db.session.commit()
        print("Seeded Supervisor and Company.")

if __name__ == "__main__":
    seed()
