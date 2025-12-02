from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    access_level = db.Column(db.String(20), default='basic')
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    payments = db.relationship('Payment', backref='user', lazy=True, cascade='all, delete-orphan')
    package_access = db.relationship('UserPackageAccess', backref='user', lazy=True, cascade='all, delete-orphan')
    sessions = db.relationship('UserSession', backref='user', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'

    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)

    def has_access_to_package(self, package_id):
        """Check if user has access to a specific package"""
        access = UserPackageAccess.query.filter_by(
            user_id=self.id, 
            package_id=package_id, 
            is_active=True
        ).first()
        
        if access and access.access_expires_at:
            return access.access_expires_at > datetime.utcnow()
        return access is not None

    def get_accessible_packages(self):
        """Get all packages the user has access to"""
        from src.models.package import Package
        
        accessible_packages = db.session.query(Package).join(
            UserPackageAccess, Package.id == UserPackageAccess.package_id
        ).filter(
            UserPackageAccess.user_id == self.id,
            UserPackageAccess.is_active == True
        ).all()
        
        # Filter out expired access
        valid_packages = []
        for package in accessible_packages:
            access = UserPackageAccess.query.filter_by(
                user_id=self.id, 
                package_id=package.id, 
                is_active=True
            ).first()
            
            if access and (not access.access_expires_at or access.access_expires_at > datetime.utcnow()):
                valid_packages.append(package)
                
        return valid_packages

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'access_level': self.access_level,
            'is_active': self.is_active,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class UserSession(db.Model):
    __tablename__ = 'user_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    session_token = db.Column(db.String(255), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def is_valid(self):
        """Check if session is still valid"""
        return self.expires_at > datetime.utcnow()

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'session_token': self.session_token,
            'expires_at': self.expires_at.isoformat(),
            'created_at': self.created_at.isoformat()
        }


class UserPackageAccess(db.Model):
    __tablename__ = 'user_package_access'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    package_id = db.Column(db.Integer, db.ForeignKey('packages.id'), nullable=False)
    payment_id = db.Column(db.Integer, db.ForeignKey('payments.id'), nullable=False)
    access_granted_at = db.Column(db.DateTime, default=datetime.utcnow)
    access_expires_at = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)

    def is_expired(self):
        """Check if access has expired"""
        if not self.access_expires_at:
            return False
        return self.access_expires_at < datetime.utcnow()

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'package_id': self.package_id,
            'payment_id': self.payment_id,
            'access_granted_at': self.access_granted_at.isoformat(),
            'access_expires_at': self.access_expires_at.isoformat() if self.access_expires_at else None,
            'is_active': self.is_active,
            'is_expired': self.is_expired()
        }

