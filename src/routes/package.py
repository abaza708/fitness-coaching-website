from flask import Blueprint, request, jsonify
from src.models.user import db
from src.models.package import Package
from src.routes.auth import require_auth, require_admin, get_current_user
from datetime import datetime

package_bp = Blueprint('package', __name__)

@package_bp.route('/', methods=['GET'])
def get_packages():
    """Get all active packages (public endpoint)"""
    try:
        packages = Package.get_active_packages()
        
        # Return public package information (without sensitive content)
        package_list = []
        for package in packages:
            package_data = package.to_dict(include_sensitive=False)
            package_list.append(package_data)
        
        return jsonify(package_list), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get packages', 'details': str(e)}), 500

@package_bp.route('/<int:package_id>', methods=['GET'])
def get_package_details(package_id):
    """Get package details"""
    try:
        package = Package.query.get(package_id)
        if not package or not package.is_active:
            return jsonify({'error': 'Package not found'}), 404
        
        # Check if user is authenticated
        user = get_current_user()
        include_sensitive = False
        
        if user and user.has_access_to_package(package_id):
            include_sensitive = True
        
        return jsonify(package.to_dict(include_sensitive=include_sensitive)), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get package details', 'details': str(e)}), 500

@package_bp.route('/my-packages', methods=['GET'])
@require_auth
def get_my_packages(user):
    """Get packages the user has access to"""
    try:
        accessible_packages = user.get_accessible_packages()
        
        package_list = []
        for package in accessible_packages:
            package_data = package.to_dict(include_sensitive=True)
            package_list.append(package_data)
        
        return jsonify(package_list), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get user packages', 'details': str(e)}), 500

@package_bp.route('/content/<int:package_id>', methods=['GET'])
@require_auth
def get_package_content(user, package_id):
    """Get package content (protected endpoint)"""
    try:
        # Check if user has access to this package
        if not user.has_access_to_package(package_id):
            return jsonify({'error': 'Access denied. Purchase this package to view content.'}), 403
        
        package = Package.query.get(package_id)
        if not package or not package.is_active:
            return jsonify({'error': 'Package not found'}), 404
        
        # Return full package content
        content_data = {
            'package': package.to_dict(include_sensitive=True),
            'access_info': {
                'has_access': True,
                'access_level': user.access_level,
                'package_type': package.package_type
            }
        }
        
        # Add specific content based on package type
        if package.package_type == 'video':
            content_data['content_type'] = 'video'
            content_data['video_url'] = package.content_url
        elif package.package_type == 'meal_plan':
            content_data['content_type'] = 'meal_plan'
            content_data['download_url'] = package.content_url
        elif package.package_type == 'one_on_one':
            content_data['content_type'] = 'one_on_one'
            content_data['zoom_link'] = package.zoom_link
            content_data['booking_instructions'] = 'Contact support to schedule your session'
        elif package.package_type == 'combo':
            content_data['content_type'] = 'combo'
            content_data['video_url'] = package.content_url
            content_data['zoom_link'] = package.zoom_link
            content_data['additional_resources'] = 'Full access to all training materials'
        
        return jsonify(content_data), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get package content', 'details': str(e)}), 500

@package_bp.route('/by-type/<package_type>', methods=['GET'])
def get_packages_by_type(package_type):
    """Get packages by type"""
    try:
        valid_types = ['video', 'meal_plan', 'one_on_one', 'combo']
        if package_type not in valid_types:
            return jsonify({'error': 'Invalid package type'}), 400
        
        packages = Package.get_packages_by_type(package_type)
        
        package_list = []
        for package in packages:
            package_data = package.to_dict(include_sensitive=False)
            package_list.append(package_data)
        
        return jsonify(package_list), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get packages by type', 'details': str(e)}), 500

@package_bp.route('/by-level/<access_level>', methods=['GET'])
def get_packages_by_level(access_level):
    """Get packages by access level"""
    try:
        valid_levels = ['basic', 'pro', 'vip']
        if access_level not in valid_levels:
            return jsonify({'error': 'Invalid access level'}), 400
        
        packages = Package.get_packages_by_access_level(access_level)
        
        package_list = []
        for package in packages:
            package_data = package.to_dict(include_sensitive=False)
            package_list.append(package_data)
        
        return jsonify(package_list), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get packages by level', 'details': str(e)}), 500

# Admin routes for package management

@package_bp.route('/admin/create', methods=['POST'])
@require_admin
def create_package(user):
    """Create a new package (admin only)"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'package_type', 'access_level', 'price_usd', 'price_usdt']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Validate package type and access level
        valid_types = ['video', 'meal_plan', 'one_on_one', 'combo']
        valid_levels = ['basic', 'pro', 'vip']
        
        if data['package_type'] not in valid_types:
            return jsonify({'error': 'Invalid package type'}), 400
        
        if data['access_level'] not in valid_levels:
            return jsonify({'error': 'Invalid access level'}), 400
        
        # Create package
        package = Package(
            name=data['name'],
            description=data.get('description', ''),
            package_type=data['package_type'],
            access_level=data['access_level'],
            price_usd=data['price_usd'],
            price_usdt=data['price_usdt'],
            content_url=data.get('content_url', ''),
            zoom_link=data.get('zoom_link', ''),
            duration_days=data.get('duration_days', 30),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(package)
        db.session.commit()
        
        return jsonify({
            'message': 'Package created successfully',
            'package': package.to_dict(include_sensitive=True)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create package', 'details': str(e)}), 500

@package_bp.route('/admin/<int:package_id>', methods=['PUT'])
@require_admin
def update_package(user, package_id):
    """Update a package (admin only)"""
    try:
        package = Package.query.get(package_id)
        if not package:
            return jsonify({'error': 'Package not found'}), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'name' in data:
            package.name = data['name']
        if 'description' in data:
            package.description = data['description']
        if 'package_type' in data:
            valid_types = ['video', 'meal_plan', 'one_on_one', 'combo']
            if data['package_type'] not in valid_types:
                return jsonify({'error': 'Invalid package type'}), 400
            package.package_type = data['package_type']
        if 'access_level' in data:
            valid_levels = ['basic', 'pro', 'vip']
            if data['access_level'] not in valid_levels:
                return jsonify({'error': 'Invalid access level'}), 400
            package.access_level = data['access_level']
        if 'price_usd' in data:
            package.price_usd = data['price_usd']
        if 'price_usdt' in data:
            package.price_usdt = data['price_usdt']
        if 'content_url' in data:
            package.content_url = data['content_url']
        if 'zoom_link' in data:
            package.zoom_link = data['zoom_link']
        if 'duration_days' in data:
            package.duration_days = data['duration_days']
        if 'is_active' in data:
            package.is_active = data['is_active']
        
        package.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Package updated successfully',
            'package': package.to_dict(include_sensitive=True)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update package', 'details': str(e)}), 500

@package_bp.route('/admin/<int:package_id>', methods=['DELETE'])
@require_admin
def delete_package(user, package_id):
    """Delete a package (admin only)"""
    try:
        package = Package.query.get(package_id)
        if not package:
            return jsonify({'error': 'Package not found'}), 404
        
        # Soft delete by setting is_active to False
        package.is_active = False
        package.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({'message': 'Package deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete package', 'details': str(e)}), 500

@package_bp.route('/admin/all', methods=['GET'])
@require_admin
def get_all_packages_admin(user):
    """Get all packages including inactive ones (admin only)"""
    try:
        packages = Package.query.all()
        
        package_list = []
        for package in packages:
            package_data = package.to_dict(include_sensitive=True)
            package_list.append(package_data)
        
        return jsonify(package_list), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get packages', 'details': str(e)}), 500

