from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity

from app import db
from app.models import Sale, UploadedFile
from app.services.upload import allowed_file, save_uploaded_file, process_file
from app.analytics.engine import AnalyticsEngine

sales_bp = Blueprint('sales', __name__)
engine = AnalyticsEngine()


@sales_bp.route('/', methods=['GET'])
@jwt_required()
def get_sales():
    """Paginated list of sales records."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    region = request.args.get('region')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    q = Sale.query
    if region:
        q = q.filter(Sale.region == region)
    if start_date:
        q = q.filter(Sale.order_date >= start_date)
    if end_date:
        q = q.filter(Sale.order_date <= end_date)

    paginated = q.order_by(Sale.order_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        'sales': [s.to_dict() for s in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page,
        'per_page': per_page
    })


@sales_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_sales():
    """Upload a CSV or Excel sales dataset."""
    user_id = int(get_jwt_identity())

    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if not file.filename:
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Only CSV and Excel files are allowed'}), 400

    upload_folder = current_app.config['UPLOAD_FOLDER']
    file_record = save_uploaded_file(file, upload_folder, user_id)

    # Process synchronously (use Celery for async in production)
    process_file(file_record, upload_folder)

    return jsonify({
        'message': 'File uploaded and processed successfully',
        'file': file_record.to_dict()
    }), 201


@sales_bp.route('/summary', methods=['GET'])
@jwt_required()
def sales_summary():
    """Aggregated sales summary with optional filters."""
    filters = _extract_filters()
    summary = engine.get_sales_summary(filters)
    return jsonify(summary)


@sales_bp.route('/uploads', methods=['GET'])
@jwt_required()
def list_uploads():
    """List all uploaded files for the current user."""
    user_id = int(get_jwt_identity())
    files = UploadedFile.query.filter_by(user_id=user_id).order_by(
        UploadedFile.upload_date.desc()
    ).all()
    return jsonify({'files': [f.to_dict() for f in files]})


@sales_bp.route('/uploads/<int:file_id>', methods=['DELETE'])
@jwt_required()
def delete_upload(file_id):
    """Delete an uploaded file and its associated sales records."""
    user_id = int(get_jwt_identity())
    file_record = UploadedFile.query.filter_by(id=file_id, user_id=user_id).first_or_404()

    Sale.query.filter_by(uploaded_file_id=file_id).delete()
    db.session.delete(file_record)
    db.session.commit()

    return jsonify({'message': 'File and associated data deleted'})


def _extract_filters():
    return {
        'start_date': request.args.get('start_date'),
        'end_date': request.args.get('end_date'),
        'region': request.args.get('region'),
        'category': request.args.get('category'),
    }
