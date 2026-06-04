from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.analytics.engine import AnalyticsEngine

dashboard_bp = Blueprint('dashboard', __name__)
engine = AnalyticsEngine()


@dashboard_bp.route('/kpis', methods=['GET'])
@jwt_required()
def get_kpis():
    """Full dashboard data in one call."""
    filters = {
        'start_date': request.args.get('start_date'),
        'end_date': request.args.get('end_date'),
        'region': request.args.get('region'),
        'category': request.args.get('category'),
    }

    kpis = engine.get_kpi_summary(filters)
    revenue_trends = engine.get_revenue_trends('monthly', filters)
    top_products = engine.get_top_products(5, filters)
    top_customers = engine.get_top_customers(5)
    by_category = engine.get_sales_by_category(filters)
    by_region = engine.get_regional_analysis(filters)

    return jsonify({
        'kpis': kpis,
        'revenue_trends': revenue_trends,
        'top_products': top_products,
        'top_customers': top_customers,
        'by_category': by_category,
        'by_region': by_region,
    })
