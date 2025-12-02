from src.models.user import db
from datetime import datetime

class Package(db.Model):
    __tablename__ = 'packages'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    package_type = db.Column(db.String(50), nullable=False)  # video, meal_plan, one_on_one, combo
    access_level = db.Column(db.String(20), nullable=False)  # basic, pro, vip
    price_usd = db.Column(db.Numeric(10, 2), nullable=False)
    price_usdt = db.Column(db.Numeric(10, 2), nullable=False)
    content_url = db.Column(db.Text)  # For video links, PDF downloads, etc.
    zoom_link = db.Column(db.Text)  # For 1-on-1 sessions
    duration_days = db.Column(db.Integer, default=30)  # Access duration in days
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    payments = db.relationship('Payment', backref='package', lazy=True)
    user_access = db.relationship('UserPackageAccess', backref='package', lazy=True)

    def __repr__(self):
        return f'<Package {self.name}>'

    def get_price(self, currency='usd'):
        """Get package price in specified currency"""
        if currency.lower() == 'usdt':
            return float(self.price_usdt)
        return float(self.price_usd)

    def is_accessible_by_level(self, user_access_level):
        """Check if package is accessible by user's access level"""
        level_hierarchy = {'basic': 1, 'pro': 2, 'vip': 3}
        user_level = level_hierarchy.get(user_access_level, 0)
        package_level = level_hierarchy.get(self.access_level, 0)
        return user_level >= package_level

    def get_content_type(self):
        """Get human-readable content type"""
        type_mapping = {
            'video': 'Training Videos',
            'meal_plan': 'Meal Plan',
            'one_on_one': '1-on-1 Coaching',
            'combo': 'Complete Package'
        }
        return type_mapping.get(self.package_type, self.package_type)

    def to_dict(self, include_sensitive=False):
        data = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'package_type': self.package_type,
            'content_type': self.get_content_type(),
            'access_level': self.access_level,
            'price_usd': float(self.price_usd),
            'price_usdt': float(self.price_usdt),
            'duration_days': self.duration_days,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        # Only include sensitive data if explicitly requested (for authenticated users)
        if include_sensitive:
            data.update({
                'content_url': self.content_url,
                'zoom_link': self.zoom_link
            })
            
        return data

    @staticmethod
    def get_active_packages():
        """Get all active packages"""
        return Package.query.filter_by(is_active=True).all()

    @staticmethod
    def get_packages_by_type(package_type):
        """Get packages by type"""
        return Package.query.filter_by(package_type=package_type, is_active=True).all()

    @staticmethod
    def get_packages_by_access_level(access_level):
        """Get packages by access level"""
        return Package.query.filter_by(access_level=access_level, is_active=True).all()

