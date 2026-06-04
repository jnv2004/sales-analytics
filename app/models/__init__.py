from app import db
from datetime import datetime
import json


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'admin' or 'user'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # Relationships
    uploaded_files = db.relationship('UploadedFile', backref='uploader', lazy='dynamic')
    analytics_reports = db.relationship('AnalyticsReport', backref='creator', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None
        }


class Product(db.Model):
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    category = db.Column(db.String(100), index=True)
    sku = db.Column(db.String(100), unique=True)
    unit_price = db.Column(db.Numeric(10, 2))
    cost_price = db.Column(db.Numeric(10, 2))
    description = db.Column(db.Text)
    region = db.Column(db.String(100), index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    sales = db.relationship('Sale', backref='product', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'sku': self.sku,
            'unit_price': float(self.unit_price) if self.unit_price else None,
            'cost_price': float(self.cost_price) if self.cost_price else None,
            'description': self.description,
            'region': self.region
        }


class Customer(db.Model):
    __tablename__ = 'customers'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    email = db.Column(db.String(120), index=True)
    phone = db.Column(db.String(30))
    region = db.Column(db.String(100), index=True)
    country = db.Column(db.String(100))
    city = db.Column(db.String(100))
    segment = db.Column(db.String(50))  # 'Enterprise', 'SMB', 'Individual'
    total_purchases = db.Column(db.Numeric(12, 2), default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    sales = db.relationship('Sale', backref='customer', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'region': self.region,
            'country': self.country,
            'city': self.city,
            'segment': self.segment,
            'total_purchases': float(self.total_purchases) if self.total_purchases else 0
        }


class Sale(db.Model):
    __tablename__ = 'sales'

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), index=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), index=True)
    uploaded_file_id = db.Column(db.Integer, db.ForeignKey('uploaded_files.id'), index=True)

    order_date = db.Column(db.Date, nullable=False, index=True)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False, index=True)
    discount = db.Column(db.Numeric(5, 2), default=0)
    profit = db.Column(db.Numeric(12, 2))
    region = db.Column(db.String(100), index=True)
    sales_channel = db.Column(db.String(50))  # 'Online', 'Retail', 'Wholesale'
    status = db.Column(db.String(30), default='completed', index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'customer_id': self.customer_id,
            'order_date': self.order_date.isoformat() if self.order_date else None,
            'quantity': self.quantity,
            'unit_price': float(self.unit_price) if self.unit_price else 0,
            'total_amount': float(self.total_amount) if self.total_amount else 0,
            'discount': float(self.discount) if self.discount else 0,
            'profit': float(self.profit) if self.profit else 0,
            'region': self.region,
            'sales_channel': self.sales_channel,
            'status': self.status,
            'product_name': self.product.name if self.product else None,
            'customer_name': self.customer.name if self.customer else None,
        }


class Transaction(db.Model):
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey('sales.id'), index=True)
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    payment_method = db.Column(db.String(50))  # 'Credit Card', 'Cash', 'Bank Transfer'
    status = db.Column(db.String(30), default='completed')
    reference_number = db.Column(db.String(100), unique=True)

    def to_dict(self):
        return {
            'id': self.id,
            'sale_id': self.sale_id,
            'transaction_date': self.transaction_date.isoformat(),
            'amount': float(self.amount),
            'payment_method': self.payment_method,
            'status': self.status,
            'reference_number': self.reference_number
        }


class UploadedFile(db.Model):
    __tablename__ = 'uploaded_files'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.Integer)
    file_type = db.Column(db.String(20))
    status = db.Column(db.String(30), default='pending')  # 'pending', 'processing', 'completed', 'error'
    rows_processed = db.Column(db.Integer, default=0)
    rows_cleaned = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)
    cleaning_report = db.Column(db.Text)  # JSON string
    upload_date = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    # Relationships
    sales = db.relationship('Sale', backref='source_file', lazy='dynamic')

    def get_cleaning_report(self):
        if self.cleaning_report:
            return json.loads(self.cleaning_report)
        return {}

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_size': self.file_size,
            'file_type': self.file_type,
            'status': self.status,
            'rows_processed': self.rows_processed,
            'rows_cleaned': self.rows_cleaned,
            'error_message': self.error_message,
            'cleaning_report': self.get_cleaning_report(),
            'upload_date': self.upload_date.isoformat()
        }


class AnalyticsReport(db.Model):
    __tablename__ = 'analytics_reports'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    report_type = db.Column(db.String(50), nullable=False, index=True)
    title = db.Column(db.String(200))
    data = db.Column(db.Text)  # JSON string
    parameters = db.Column(db.Text)  # JSON string — filters used
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def get_data(self):
        return json.loads(self.data) if self.data else {}

    def get_parameters(self):
        return json.loads(self.parameters) if self.parameters else {}

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'report_type': self.report_type,
            'title': self.title,
            'data': self.get_data(),
            'parameters': self.get_parameters(),
            'created_at': self.created_at.isoformat()
        }
