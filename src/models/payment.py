from src.models.user import db
from datetime import datetime
import json

class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    package_id = db.Column(db.Integer, db.ForeignKey('packages.id'), nullable=False)
    payment_method = db.Column(db.String(20), nullable=False)  # tron, paypal
    transaction_id = db.Column(db.String(255), unique=True, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(10), nullable=False)  # USD, USDT
    status = db.Column(db.String(20), default='pending')  # pending, completed, failed, refunded
    tron_wallet_address = db.Column(db.String(100))  # For TRON payments
    paypal_payment_id = db.Column(db.String(100))  # For PayPal payments
    blockchain_hash = db.Column(db.String(255))  # For TRON transaction hash
    payment_data = db.Column(db.JSON)  # Additional payment metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Payment {self.transaction_id}>'

    def is_completed(self):
        """Check if payment is completed"""
        return self.status == 'completed'

    def is_pending(self):
        """Check if payment is pending"""
        return self.status == 'pending'

    def is_failed(self):
        """Check if payment is failed"""
        return self.status == 'failed'

    def mark_completed(self, blockchain_hash=None, paypal_payment_id=None):
        """Mark payment as completed"""
        self.status = 'completed'
        self.updated_at = datetime.utcnow()
        
        if blockchain_hash:
            self.blockchain_hash = blockchain_hash
        if paypal_payment_id:
            self.paypal_payment_id = paypal_payment_id
            
        db.session.commit()

    def mark_failed(self, reason=None):
        """Mark payment as failed"""
        self.status = 'failed'
        self.updated_at = datetime.utcnow()
        
        if reason:
            if not self.payment_data:
                self.payment_data = {}
            self.payment_data['failure_reason'] = reason
            
        db.session.commit()

    def set_payment_data(self, data):
        """Set additional payment data"""
        if isinstance(data, dict):
            self.payment_data = data
        else:
            self.payment_data = json.loads(data) if isinstance(data, str) else {}

    def get_payment_data(self):
        """Get payment data as dictionary"""
        return self.payment_data or {}

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'package_id': self.package_id,
            'payment_method': self.payment_method,
            'transaction_id': self.transaction_id,
            'amount': float(self.amount),
            'currency': self.currency,
            'status': self.status,
            'tron_wallet_address': self.tron_wallet_address,
            'paypal_payment_id': self.paypal_payment_id,
            'blockchain_hash': self.blockchain_hash,
            'payment_data': self.get_payment_data(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def create_payment(user_id, package_id, payment_method, amount, currency, transaction_id=None):
        """Create a new payment record"""
        from uuid import uuid4
        
        if not transaction_id:
            transaction_id = f"{payment_method}_{uuid4().hex[:16]}"
            
        payment = Payment(
            user_id=user_id,
            package_id=package_id,
            payment_method=payment_method,
            transaction_id=transaction_id,
            amount=amount,
            currency=currency,
            status='pending'
        )
        
        db.session.add(payment)
        db.session.commit()
        return payment

    @staticmethod
    def get_by_transaction_id(transaction_id):
        """Get payment by transaction ID"""
        return Payment.query.filter_by(transaction_id=transaction_id).first()

    @staticmethod
    def get_user_payments(user_id, status=None):
        """Get payments for a specific user"""
        query = Payment.query.filter_by(user_id=user_id)
        if status:
            query = query.filter_by(status=status)
        return query.order_by(Payment.created_at.desc()).all()

    @staticmethod
    def get_pending_payments():
        """Get all pending payments"""
        return Payment.query.filter_by(status='pending').all()


class AdminSettings(db.Model):
    __tablename__ = 'admin_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(100), unique=True, nullable=False)
    setting_value = db.Column(db.Text)
    description = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<AdminSettings {self.setting_key}>'

    def to_dict(self):
        return {
            'id': self.id,
            'setting_key': self.setting_key,
            'setting_value': self.setting_value,
            'description': self.description,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def get_setting(key, default=None):
        """Get a setting value by key"""
        setting = AdminSettings.query.filter_by(setting_key=key).first()
        return setting.setting_value if setting else default

    @staticmethod
    def set_setting(key, value, description=None):
        """Set a setting value"""
        setting = AdminSettings.query.filter_by(setting_key=key).first()
        if setting:
            setting.setting_value = value
            if description:
                setting.description = description
            setting.updated_at = datetime.utcnow()
        else:
            setting = AdminSettings(
                setting_key=key,
                setting_value=value,
                description=description
            )
            db.session.add(setting)
        
        db.session.commit()
        return setting

