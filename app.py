import os
from flask import Flask
from extensions import db, login_manager

def create_app():
    app = Flask(__name__)

    # Configuration
    app.config['SECRET_KEY'] = 'dev-secret-key'  # Change for production
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///i_u_link.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    from auth_routes import auth_bp
    from supervisor_routes import supervisor_bp
    from company_routes import company_bp
    from student_routes import student_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(supervisor_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(student_bp)

    return app

app = create_app()

@app.route('/')
def index():
    return "<h1>Welcome to I-U Link</h1><a href='/login'>Login</a>"

if __name__ == '__main__':
    app.run(debug=True)
