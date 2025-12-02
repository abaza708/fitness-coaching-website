from flask import Blueprint, request, jsonify
from src.models.user import db, User, UserPackageAccess
from src.models.package import Package
from src.models.payment import Payment, AdminSettings
from src.routes.auth import require_auth, get_current_user
from datetime import datetime, timedelta
import requests
import json
import uuid

payment_bp = Blueprint('payment', __name__)

# TRON API Configuration
TRON_API_BASE = "https://api.trongrid.io"
TRON_SCAN_API = "https://apilist.tronscanapi.com/api"

@payment_bp.route('/initiate', methods=['POST'])
@require_auth
def initiate_payment(user):
    """Initiate a payment for a package"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('package_id') or not data.get('payment_method'):
            return jsonify({'error': 'Package ID and payment method are required'}), 400
        
        package_id = data['package_id']
        payment_method = data['payment_method'].lower()
        
        if payment_method not in ['tron', 'paypal']:
            return jsonify({'error': 'Invalid payment method. Use "tron" or "paypal"'}), 400
        
        # Get package
        package = Package.query.get(package_id)
        if not package or not package.is_active:
            return jsonify({'error': 'Package not found or inactive'}), 404
        
        # Check if user already has access to this package
        if user.has_access_to_package(package_id):
            return jsonify({'error': 'You already have access to this package'}), 400
        
        # Determine currency and amount
        if payment_method == 'tron':
            currency = 'USDT'
            amount = package.price_usdt
        else:  # paypal
            currency = 'USD'
            amount = package.price_usd
        
        # Create payment record
        transaction_id = f"{payment_method}_{uuid.uuid4().hex[:16]}"
        payment = Payment.create_payment(
            user_id=user.id,
            package_id=package_id,
            payment_method=payment_method,
            amount=amount,
            currency=currency,
            transaction_id=transaction_id
        )
        
        # Prepare payment response based on method
        if payment_method == 'tron':
            response_data = {
                'payment_id': payment.id,
                'transaction_id': transaction_id,
                'payment_method': 'tron',
                'amount': float(amount),
                'currency': 'USDT',
                'wallet_address': AdminSettings.get_setting('tron_wallet_address'),
                'instructions': 'Send the exact USDT amount to the wallet address above using TRC20 network',
                'verification_url': f'/api/payment/verify-tron/{payment.id}'
            }
        else:  # paypal
            paypal_data = create_paypal_payment(package, amount, transaction_id)
            if paypal_data.get('error'):
                payment.mark_failed(paypal_data['error'])
                return jsonify({'error': 'Failed to create PayPal payment', 'details': paypal_data['error']}), 500
            
            response_data = {
                'payment_id': payment.id,
                'transaction_id': transaction_id,
                'payment_method': 'paypal',
                'amount': float(amount),
                'currency': 'USD',
                'paypal_payment_url': paypal_data.get('approval_url'),
                'paypal_payment_id': paypal_data.get('payment_id')
            }
            
            # Store PayPal payment ID
            payment.paypal_payment_id = paypal_data.get('payment_id')
            db.session.commit()
        
        return jsonify(response_data), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to initiate payment', 'details': str(e)}), 500

@payment_bp.route('/verify-tron/<int:payment_id>', methods=['POST'])
@require_auth
def verify_tron_payment(user, payment_id):
    """Verify TRON USDT payment"""
    try:
        # Get payment record
        payment = Payment.query.get(payment_id)
        if not payment or payment.user_id != user.id:
            return jsonify({'error': 'Payment not found'}), 404
        
        if payment.is_completed():
            return jsonify({'error': 'Payment already completed'}), 400
        
        data = request.get_json()
        transaction_hash = data.get('transaction_hash')
        
        if not transaction_hash:
            return jsonify({'error': 'Transaction hash is required'}), 400
        
        # Verify transaction on TRON blockchain
        verification_result = verify_tron_transaction(
            transaction_hash,
            AdminSettings.get_setting('tron_wallet_address'),
            float(payment.amount)
        )
        
        if verification_result['success']:
            # Mark payment as completed
            payment.mark_completed(blockchain_hash=transaction_hash)
            
            # Grant package access
            grant_package_access(payment)
            
            return jsonify({
                'message': 'Payment verified successfully',
                'payment': payment.to_dict(),
                'access_granted': True
            }), 200
        else:
            return jsonify({
                'error': 'Payment verification failed',
                'details': verification_result.get('error', 'Transaction not found or invalid')
            }), 400
            
    except Exception as e:
        return jsonify({'error': 'Failed to verify payment', 'details': str(e)}), 500

@payment_bp.route('/verify-paypal/<int:payment_id>', methods=['POST'])
@require_auth
def verify_paypal_payment(user, payment_id):
    """Verify PayPal payment"""
    try:
        # Get payment record
        payment = Payment.query.get(payment_id)
        if not payment or payment.user_id != user.id:
            return jsonify({'error': 'Payment not found'}), 404
        
        if payment.is_completed():
            return jsonify({'error': 'Payment already completed'}), 400
        
        data = request.get_json()
        paypal_payment_id = data.get('paypal_payment_id')
        payer_id = data.get('payer_id')
        
        if not paypal_payment_id or not payer_id:
            return jsonify({'error': 'PayPal payment ID and payer ID are required'}), 400
        
        # Execute PayPal payment
        execution_result = execute_paypal_payment(paypal_payment_id, payer_id)
        
        if execution_result['success']:
            # Mark payment as completed
            payment.mark_completed(paypal_payment_id=paypal_payment_id)
            payment.set_payment_data({
                'payer_id': payer_id,
                'paypal_response': execution_result.get('response', {})
            })
            db.session.commit()
            
            # Grant package access
            grant_package_access(payment)
            
            return jsonify({
                'message': 'Payment verified successfully',
                'payment': payment.to_dict(),
                'access_granted': True
            }), 200
        else:
            return jsonify({
                'error': 'Payment verification failed',
                'details': execution_result.get('error', 'PayPal payment execution failed')
            }), 400
            
    except Exception as e:
        return jsonify({'error': 'Failed to verify payment', 'details': str(e)}), 500

@payment_bp.route('/status/<int:payment_id>', methods=['GET'])
@require_auth
def get_payment_status(user, payment_id):
    """Get payment status"""
    try:
        payment = Payment.query.get(payment_id)
        if not payment or payment.user_id != user.id:
            return jsonify({'error': 'Payment not found'}), 404
        
        return jsonify(payment.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get payment status', 'details': str(e)}), 500

@payment_bp.route('/history', methods=['GET'])
@require_auth
def get_payment_history(user):
    """Get user's payment history"""
    try:
        payments = Payment.get_user_payments(user.id)
        return jsonify([payment.to_dict() for payment in payments]), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get payment history', 'details': str(e)}), 500

def verify_tron_transaction(tx_hash, expected_to_address, expected_amount):
    """Verify TRON USDT transaction"""
    try:
        # Get transaction details from TronGrid API
        url = f"{TRON_API_BASE}/v1/transactions/{tx_hash}"
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            return {'success': False, 'error': 'Transaction not found'}
        
        tx_data = response.json()
        
        # Check if transaction is successful
        if not tx_data.get('ret') or tx_data['ret'][0].get('contractRet') != 'SUCCESS':
            return {'success': False, 'error': 'Transaction failed'}
        
        # Check contract calls for USDT transfer
        contracts = tx_data.get('raw_data', {}).get('contract', [])
        
        for contract in contracts:
            if contract.get('type') == 'TriggerSmartContract':
                parameter = contract.get('parameter', {}).get('value', {})
                
                # USDT contract address on TRON
                usdt_contract = 'TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t'
                
                if parameter.get('contract_address') == usdt_contract:
                    # Decode transfer data
                    data = parameter.get('data', '')
                    if data.startswith('a9059cbb'):  # transfer method signature
                        # Extract recipient address and amount from data
                        to_address = '41' + data[32:72]  # Convert to hex address
                        amount_hex = data[72:136]
                        amount = int(amount_hex, 16) / 1000000  # USDT has 6 decimals
                        
                        # Convert hex address to base58
                        to_address_base58 = hex_to_base58(to_address)
                        
                        # Verify recipient and amount
                        if to_address_base58 == expected_to_address and abs(amount - expected_amount) < 0.01:
                            return {'success': True, 'amount': amount, 'to_address': to_address_base58}
        
        return {'success': False, 'error': 'USDT transfer not found in transaction'}
        
    except Exception as e:
        return {'success': False, 'error': f'Verification error: {str(e)}'}

def hex_to_base58(hex_address):
    """Convert hex address to base58 (simplified for TRON)"""
    # This is a simplified implementation
    # In production, use proper TRON address conversion library
    try:
        import base58
        import hashlib
        
        # Remove '41' prefix and convert to bytes
        address_bytes = bytes.fromhex(hex_address[2:])
        
        # Add TRON address prefix
        full_address = bytes.fromhex('41') + address_bytes
        
        # Calculate checksum
        hash1 = hashlib.sha256(full_address).digest()
        hash2 = hashlib.sha256(hash1).digest()
        checksum = hash2[:4]
        
        # Encode with base58
        return base58.b58encode(full_address + checksum).decode()
        
    except Exception:
        # Fallback: return original if conversion fails
        return hex_address

def create_paypal_payment(package, amount, transaction_id):
    """Create PayPal payment (simplified implementation)"""
    try:
        # This is a simplified implementation
        # In production, use PayPal SDK with proper credentials
        
        paypal_email = AdminSettings.get_setting('paypal_email')
        
        # For demo purposes, return mock PayPal data
        # In production, integrate with PayPal REST API
        return {
            'payment_id': f'PAY-{uuid.uuid4().hex[:16]}',
            'approval_url': f'https://www.sandbox.paypal.com/cgi-bin/webscr?cmd=_express-checkout&token=EC-{uuid.uuid4().hex[:16]}',
            'paypal_email': paypal_email
        }
        
    except Exception as e:
        return {'error': str(e)}

def execute_paypal_payment(payment_id, payer_id):
    """Execute PayPal payment (simplified implementation)"""
    try:
        # This is a simplified implementation
        # In production, use PayPal SDK to execute payment
        
        # For demo purposes, assume payment is successful
        # In production, make actual API call to PayPal
        return {
            'success': True,
            'response': {
                'payment_id': payment_id,
                'payer_id': payer_id,
                'state': 'approved'
            }
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def grant_package_access(payment):
    """Grant user access to package after successful payment"""
    try:
        # Get package to determine access duration
        package = Package.query.get(payment.package_id)
        if not package:
            return False
        
        # Calculate access expiration
        access_expires_at = None
        if package.duration_days:
            access_expires_at = datetime.utcnow() + timedelta(days=package.duration_days)
        
        # Create access record
        access = UserPackageAccess(
            user_id=payment.user_id,
            package_id=payment.package_id,
            payment_id=payment.id,
            access_expires_at=access_expires_at
        )
        
        db.session.add(access)
        db.session.commit()
        
        return True
        
    except Exception as e:
        db.session.rollback()
        print(f"Error granting package access: {e}")
        return False

