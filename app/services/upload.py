import os
import uuid
import pandas as pd
import json
from datetime import datetime
from werkzeug.utils import secure_filename

from app import db
from app.models import UploadedFile, Sale, Product, Customer
from app.services.cleaning import DataCleaningPipeline


ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}


def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file, upload_folder: str, user_id: int) -> UploadedFile:
    """Save file to disk and create DB record."""
    original_filename = secure_filename(file.filename)
    ext = original_filename.rsplit('.', 1)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}.{ext}"
    file_path = os.path.join(upload_folder, unique_filename)
    file.save(file_path)

    file_record = UploadedFile(
        user_id=user_id,
        filename=unique_filename,
        original_filename=original_filename,
        file_size=os.path.getsize(file_path),
        file_type=ext,
        status='pending'
    )
    db.session.add(file_record)
    db.session.commit()
    return file_record


def process_file(file_record: UploadedFile, upload_folder: str):
    """
    Read, clean, and ingest a sales data file into the database.
    Updates the UploadedFile record with status and cleaning report.
    """
    file_record.status = 'processing'
    db.session.commit()

    file_path = os.path.join(upload_folder, file_record.filename)

    try:
        # Read the file
        if file_record.file_type == 'csv':
            df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip')
        else:
            df = pd.read_excel(file_path)

        file_record.rows_processed = len(df)

        # Run cleaning pipeline
        pipeline = DataCleaningPipeline()
        df_clean, report = pipeline.clean(df)
        file_record.rows_cleaned = len(df_clean)
        file_record.cleaning_report = json.dumps(report)

        # Ingest cleaned data
        _ingest_dataframe(df_clean, file_record.id)

        file_record.status = 'completed'

    except Exception as e:
        file_record.status = 'error'
        file_record.error_message = str(e)

    db.session.commit()


def _ingest_dataframe(df: pd.DataFrame, file_id: int):
    """Parse cleaned DataFrame and upsert Products, Customers, and Sales."""
    for _, row in df.iterrows():
        # Upsert product
        product_name = str(row.get('product_name', 'Unknown Product'))
        product = Product.query.filter_by(name=product_name).first()
        if not product:
            product = Product(
                name=product_name,
                category=str(row.get('category', 'General')),
                unit_price=_safe_float(row.get('unit_price', 0)),
                cost_price=_safe_float(row.get('cost_price', 0)),
                region=str(row.get('region', 'Unknown'))
            )
            db.session.add(product)
            db.session.flush()

        # Upsert customer
        customer_name = str(row.get('customer_name', 'Unknown Customer'))
        customer = Customer.query.filter_by(name=customer_name).first()
        if not customer:
            customer = Customer(
                name=customer_name,
                email=str(row.get('customer_email', '')),
                region=str(row.get('region', 'Unknown'))
            )
            db.session.add(customer)
            db.session.flush()

        # Create sale record
        order_date = row.get('order_date')
        if pd.isnull(order_date) or order_date is None:
            order_date = datetime.today().date()
        elif hasattr(order_date, 'date'):
            order_date = order_date.date()

        sale = Sale(
            product_id=product.id,
            customer_id=customer.id,
            uploaded_file_id=file_id,
            order_date=order_date,
            quantity=int(_safe_float(row.get('quantity', 1))),
            unit_price=_safe_float(row.get('unit_price', 0)),
            total_amount=_safe_float(row.get('total_amount', 0)),
            discount=_safe_float(row.get('discount', 0)),
            profit=_safe_float(row.get('profit', 0)),
            region=str(row.get('region', 'Unknown')),
            sales_channel=str(row.get('sales_channel', 'Online')),
            status='completed'
        )
        db.session.add(sale)

        # Update customer total
        customer.total_purchases = float(customer.total_purchases or 0) + float(sale.total_amount)

    db.session.commit()


def _safe_float(val) -> float:
    try:
        return float(val) if val is not None and str(val) != 'nan' else 0.0
    except (ValueError, TypeError):
        return 0.0
