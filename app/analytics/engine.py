from sqlalchemy import func, extract, text
from datetime import datetime, timedelta
from app import db
from app.models import Sale, Product, Customer, User, UploadedFile
import pandas as pd
import numpy as np


class AnalyticsEngine:
    """Core analytics calculation engine for sales data."""

    def get_kpi_summary(self, filters: dict = None) -> dict:
        """Get high-level KPI cards for the dashboard."""
        q = self._apply_sale_filters(db.session.query(Sale), filters)

        total_revenue = q.with_entities(func.coalesce(func.sum(Sale.total_amount), 0)).scalar()
        total_orders = q.count()
        total_profit = q.with_entities(func.coalesce(func.sum(Sale.profit), 0)).scalar()
        avg_order_value = float(total_revenue) / total_orders if total_orders > 0 else 0

        # Current vs previous month
        now = datetime.utcnow()
        current_month_start = now.replace(day=1)
        prev_month_start = (current_month_start - timedelta(days=1)).replace(day=1)

        current_revenue = db.session.query(
            func.coalesce(func.sum(Sale.total_amount), 0)
        ).filter(Sale.order_date >= current_month_start.date()).scalar()

        prev_revenue = db.session.query(
            func.coalesce(func.sum(Sale.total_amount), 0)
        ).filter(
            Sale.order_date >= prev_month_start.date(),
            Sale.order_date < current_month_start.date()
        ).scalar()

        growth = 0
        if float(prev_revenue) > 0:
            growth = ((float(current_revenue) - float(prev_revenue)) / float(prev_revenue)) * 100

        total_customers = db.session.query(func.count(Customer.id)).scalar()
        total_products = db.session.query(func.count(Product.id)).scalar()

        return {
            'total_revenue': round(float(total_revenue), 2),
            'total_orders': total_orders,
            'total_profit': round(float(total_profit), 2),
            'avg_order_value': round(avg_order_value, 2),
            'monthly_growth': round(growth, 2),
            'current_month_revenue': round(float(current_revenue), 2),
            'total_customers': total_customers,
            'total_products': total_products,
        }

    def get_revenue_trends(self, period: str = 'monthly', filters: dict = None) -> list:
        """Get revenue aggregated by day/month/year."""
        if period == 'daily':
            date_trunc = func.date_trunc('day', Sale.order_date)
        elif period == 'yearly':
            date_trunc = func.date_trunc('year', Sale.order_date)
        else:
            date_trunc = func.date_trunc('month', Sale.order_date)

        q = db.session.query(
            date_trunc.label('period'),
            func.sum(Sale.total_amount).label('revenue'),
            func.sum(Sale.profit).label('profit'),
            func.count(Sale.id).label('orders')
        )
        q = self._apply_sale_filters(q, filters)
        results = q.group_by('period').order_by('period').all()

        return [
            {
                'period': r.period.strftime('%Y-%m-%d') if r.period else None,
                'revenue': round(float(r.revenue or 0), 2),
                'profit': round(float(r.profit or 0), 2),
                'orders': r.orders
            }
            for r in results
        ]

    def get_top_products(self, limit: int = 10, filters: dict = None) -> list:
        """Get best-selling products by revenue."""
        q = db.session.query(
            Product.name,
            Product.category,
            func.sum(Sale.total_amount).label('revenue'),
            func.sum(Sale.quantity).label('units_sold'),
            func.sum(Sale.profit).label('profit'),
            func.count(Sale.id).label('orders')
        ).join(Sale, Sale.product_id == Product.id)
        q = self._apply_sale_filters(q, filters, join_sale=False)
        results = q.group_by(Product.id, Product.name, Product.category) \
                   .order_by(func.sum(Sale.total_amount).desc()) \
                   .limit(limit).all()

        return [
            {
                'name': r.name,
                'category': r.category,
                'revenue': round(float(r.revenue or 0), 2),
                'units_sold': int(r.units_sold or 0),
                'profit': round(float(r.profit or 0), 2),
                'orders': r.orders
            }
            for r in results
        ]

    def get_top_customers(self, limit: int = 10, filters: dict = None) -> list:
        """Get customers ranked by total spend."""
        results = db.session.query(
            Customer.name,
            Customer.region,
            Customer.segment,
            func.sum(Sale.total_amount).label('total_spent'),
            func.count(Sale.id).label('order_count'),
            func.avg(Sale.total_amount).label('avg_order')
        ).join(Sale, Sale.customer_id == Customer.id) \
         .group_by(Customer.id, Customer.name, Customer.region, Customer.segment) \
         .order_by(func.sum(Sale.total_amount).desc()) \
         .limit(limit).all()

        return [
            {
                'name': r.name,
                'region': r.region,
                'segment': r.segment,
                'total_spent': round(float(r.total_spent or 0), 2),
                'order_count': r.order_count,
                'avg_order': round(float(r.avg_order or 0), 2)
            }
            for r in results
        ]

    def get_sales_by_category(self, filters: dict = None) -> list:
        """Get revenue breakdown by product category."""
        results = db.session.query(
            Product.category,
            func.sum(Sale.total_amount).label('revenue'),
            func.count(Sale.id).label('orders')
        ).join(Sale, Sale.product_id == Product.id) \
         .group_by(Product.category) \
         .order_by(func.sum(Sale.total_amount).desc()).all()

        return [
            {
                'category': r.category or 'Uncategorized',
                'revenue': round(float(r.revenue or 0), 2),
                'orders': r.orders
            }
            for r in results
        ]

    def get_regional_analysis(self, filters: dict = None) -> list:
        """Revenue and orders broken down by region."""
        results = db.session.query(
            Sale.region,
            func.sum(Sale.total_amount).label('revenue'),
            func.sum(Sale.profit).label('profit'),
            func.count(Sale.id).label('orders')
        ).group_by(Sale.region) \
         .order_by(func.sum(Sale.total_amount).desc()).all()

        return [
            {
                'region': r.region or 'Unknown',
                'revenue': round(float(r.revenue or 0), 2),
                'profit': round(float(r.profit or 0), 2),
                'orders': r.orders
            }
            for r in results
        ]

    def get_customer_segmentation(self) -> dict:
        """Customer segmentation analysis."""
        total = Customer.query.count()
        if total == 0:
            return {}

        segments = db.session.query(
            Customer.segment,
            func.count(Customer.id).label('count')
        ).group_by(Customer.segment).all()

        return {
            'segments': [
                {'segment': s.segment or 'Unknown', 'count': s.count,
                 'percentage': round((s.count / total) * 100, 1)}
                for s in segments
            ],
            'total': total
        }

    def get_sales_summary(self, filters: dict = None) -> dict:
        """A combined summary used by /sales/summary endpoint."""
        return {
            'kpis': self.get_kpi_summary(filters),
            'revenue_trends': self.get_revenue_trends('monthly', filters),
            'top_products': self.get_top_products(5, filters),
            'by_category': self.get_sales_by_category(filters),
            'by_region': self.get_regional_analysis(filters),
        }

    def get_revenue_forecast(self, months_ahead: int = 6) -> list:
        """Simple linear regression forecast on monthly revenue."""
        try:
            from sklearn.linear_model import LinearRegression

            monthly = db.session.query(
                func.date_trunc('month', Sale.order_date).label('month'),
                func.sum(Sale.total_amount).label('revenue')
            ).group_by('month').order_by('month').all()

            if len(monthly) < 3:
                return []

            revenues = [float(r.revenue or 0) for r in monthly]
            X = np.array(range(len(revenues))).reshape(-1, 1)
            y = np.array(revenues)

            model = LinearRegression().fit(X, y)
            forecast_indices = np.array(range(len(revenues), len(revenues) + months_ahead)).reshape(-1, 1)
            predicted = model.predict(forecast_indices)

            last_date = monthly[-1].month
            result = []
            for i, val in enumerate(predicted):
                from dateutil.relativedelta import relativedelta
                future_date = last_date + relativedelta(months=i + 1)
                result.append({
                    'period': future_date.strftime('%Y-%m'),
                    'forecasted_revenue': round(max(float(val), 0), 2),
                    'is_forecast': True
                })
            return result
        except Exception as e:
            return [{'error': str(e)}]

    def _apply_sale_filters(self, q, filters: dict, join_sale: bool = True):
        """Apply common date/region/product filters to a query."""
        if not filters:
            return q
        if filters.get('start_date'):
            q = q.filter(Sale.order_date >= filters['start_date'])
        if filters.get('end_date'):
            q = q.filter(Sale.order_date <= filters['end_date'])
        if filters.get('region'):
            q = q.filter(Sale.region == filters['region'])
        if filters.get('category') and join_sale:
            q = q.join(Product, Sale.product_id == Product.id).filter(
                Product.category == filters['category']
            )
        return q
