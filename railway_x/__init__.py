import os
from flask import Flask
from flask_login import LoginManager
from dotenv import load_dotenv
from railway_x.models import db, User

load_dotenv()

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

def create_app():
    app = Flask(__name__)
    
    # Configurations
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-dev-secret-key-999')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///railwayx.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from railway_x.routes.auth import auth_bp
    from railway_x.routes.main import main_bp
    from railway_x.routes.dashboard import dashboard_bp
    from railway_x.routes.admin import admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(admin_bp)

    # Initialize tables and seed admin / mock configuration if needed
    with app.app_context():
        db.create_all()
        seed_data()

    return app

def seed_data():
    # Helper to seed default admin user and default settings if empty
    from railway_x.models import User, APIConfig, Notice
    
    # Check if admin already exists
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@railwayx.com',
            is_verified=True,
            is_admin=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
    # Check if default settings exist
    if not APIConfig.query.filter_by(key='API_MODE').first():
        db.session.add(APIConfig(key='API_MODE', value='MOCK', description='Mode of API operations: MOCK or LIVE'))
        db.session.add(APIConfig(key='RAPIDAPI_KEY', value='', description='RapidAPI access credential key'))
        
    # Seed a welcome notice
    if not Notice.query.first():
        db.session.add(Notice(
            title='Welcome to RailWayX Portal!',
            content='Welcome to India\'s smartest and most aesthetic railway monitoring system. View schedules, track statuses, and check seat availabilities instantly.',
            is_active=True
        ))
        
    db.session.commit()
