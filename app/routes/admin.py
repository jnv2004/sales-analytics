from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from functools import wraps

from app import db
from app.models import User, UploadedFile, Sale, Product, Customer

admin_bp = Blueprint('admin', __name__)


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return fn(*args, **kwargs)
    return wrapper


@admin_bp.route('/stats', methods=['GET'])
@admin_required
def platform_stats():
    """High-level platform statistics for admin panel."""
    return jsonify({
        'total_users': User.query.count(),
        'active_users': User.query.filter_by(is_active=True).count(),
        'total_files': UploadedFile.query.count(),
        'pending_files': UploadedFile.query.filter_by(status='pending').count(),
        'error_files': UploadedFile.query.filter_by(status='error').count(),
        'total_sales': Sale.query.count(),
        'total_products': Product.query.count(),
        'total_customers': Customer.query.count(),
    })


@admin_bp.route('/users', methods=['GET'])
@admin_required
def list_users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    paginated = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return jsonify({
        'users': [u.to_dict() for u in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages
    })


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    if 'is_active' in data:
        user.is_active = data['is_active']
    if 'role' in data and data['role'] in ('admin', 'user'):
        user.role = data['role']
    db.session.commit()
    return jsonify({'message': 'User updated', 'user': user.to_dict()})


@admin_bp.route('/files', methods=['GET'])
@admin_required
def list_all_files():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    q = UploadedFile.query
    if status:
        q = q.filter_by(status=status)
    paginated = q.order_by(UploadedFile.upload_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return jsonify({
        'files': [f.to_dict() for f in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages
    })


@admin_bp.route('/files/<int:file_id>', methods=['DELETE'])
@admin_required
def delete_file(file_id):
    file_record = UploadedFile.query.get_or_404(file_id)
    Sale.query.filter_by(uploaded_file_id=file_id).delete()
    db.session.delete(file_record)
    db.session.commit()
    return jsonify({'message': 'File and associated data deleted'})
