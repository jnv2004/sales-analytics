from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required
import io
import json

from app.analytics.engine import AnalyticsEngine

analytics_bp = Blueprint('analytics', __name__)
engine = AnalyticsEngine()


def _get_filters():
    return {
        'start_date': request.args.get('start_date'),
        'end_date': request.args.get('end_date'),
        'region': request.args.get('region'),
        'category': request.args.get('category'),
    }


@analytics_bp.route('/revenue', methods=['GET'])
@jwt_required()
def revenue_trends():
    period = request.args.get('period', 'monthly')
    filters = _get_filters()
    data = engine.get_revenue_trends(period, filters)
    return jsonify({'data': data, 'period': period})


@analytics_bp.route('/top-products', methods=['GET'])
@jwt_required()
def top_products():
    limit = request.args.get('limit', 10, type=int)
    filters = _get_filters()
    data = engine.get_top_products(limit, filters)
    return jsonify({'data': data})


@analytics_bp.route('/top-customers', methods=['GET'])
@jwt_required()
def top_customers():
    limit = request.args.get('limit', 10, type=int)
    data = engine.get_top_customers(limit)
    return jsonify({'data': data})


@analytics_bp.route('/customer-insights', methods=['GET'])
@jwt_required()
def customer_insights():
    segmentation = engine.get_customer_segmentation()
    top = engine.get_top_customers(5)
    regional = engine.get_regional_analysis()
    return jsonify({
        'segmentation': segmentation,
        'top_customers': top,
        'regional': regional
    })


@analytics_bp.route('/categories', methods=['GET'])
@jwt_required()
def by_category():
    filters = _get_filters()
    data = engine.get_sales_by_category(filters)
    return jsonify({'data': data})


@analytics_bp.route('/regions', methods=['GET'])
@jwt_required()
def by_region():
    filters = _get_filters()
    data = engine.get_regional_analysis(filters)
    return jsonify({'data': data})


@analytics_bp.route('/forecast', methods=['GET'])
@jwt_required()
def revenue_forecast():
    months = request.args.get('months', 6, type=int)
    # Get historical + forecast
    historical = engine.get_revenue_trends('monthly')
    forecast = engine.get_revenue_forecast(months)
    for h in historical:
        h['is_forecast'] = False
    return jsonify({'historical': historical, 'forecast': forecast})


@analytics_bp.route('/export', methods=['GET'])
@jwt_required()
def export_data():
    """Export analytics data as CSV."""
    import pandas as pd
    export_type = request.args.get('type', 'revenue')

    if export_type == 'revenue':
        data = engine.get_revenue_trends('monthly')
    elif export_type == 'products':
        data = engine.get_top_products(50)
    elif export_type == 'customers':
        data = engine.get_top_customers(50)
    else:
        data = engine.get_revenue_trends('monthly')

    df = pd.DataFrame(data)
    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)

    return send_file(
        output,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'{export_type}_export.csv'
    )
