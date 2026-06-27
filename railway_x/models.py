import datetime
import json
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from bcrypt import hashpw, gensalt, checkpw

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    otp_code = db.Column(db.String(6), nullable=True)
    otp_expiry = db.Column(db.DateTime, nullable=True)
    is_verified = db.Column(db.Boolean, default=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    # Relationships
    searches = db.relationship('SearchHistory', backref='user', lazy=True, cascade="all, delete-orphan")
    favorites = db.relationship('FavoriteTrain', backref='user', lazy=True, cascade="all, delete-orphan")
    saved_pnrs = db.relationship('SavedPNR', backref='user', lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = hashpw(password.encode('utf-8'), gensalt()).decode('utf-8')

    def check_password(self, password):
        return checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

class SearchHistory(db.Model):
    __tablename__ = 'search_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    search_type = db.Column(db.String(50), nullable=False)  # 'PNR', 'LIVE_STATUS', 'SEAT', 'SCHEDULE', etc.
    query_params = db.Column(db.Text, nullable=False)  # JSON-encoded parameters
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    @property
    def params_dict(self):
        try:
            return json.loads(self.query_params)
        except Exception:
            return {}

    @params_dict.setter
    def params_dict(self, val):
        self.query_params = json.dumps(val)

class FavoriteTrain(db.Model):
    __tablename__ = 'favorite_trains'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    train_number = db.Column(db.String(10), nullable=False)
    train_name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class SavedPNR(db.Model):
    __tablename__ = 'saved_pnrs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    pnr_number = db.Column(db.String(10), nullable=False)
    note = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Notice(db.Model):
    __tablename__ = 'notices'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class APIConfig(db.Model):
    __tablename__ = 'api_configs'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False)
    value = db.Column(db.String(255), nullable=True)
    description = db.Column(db.String(200), nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
