from app import app
from extensions import db
import models  # Important to register models with SQLAlchemy

def verify():
    with app.app_context():
        try:
            db.create_all()
            print("Database tables created successfully.")
        except Exception as e:
            print(f"Error creating database: {e}")

if __name__ == "__main__":
    verify()
