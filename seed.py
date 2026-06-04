"""
Standalone seed script — run with: python seed.py
No flask CLI required.
"""
import os
import sys
import random
from datetime import date, timedelta

# Make sure we load .env
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from run import app
from app import db, bcrypt
from app.models import User, Product, Customer, Sale


def seed():
    with app.app_context():
        print("Creating tables...")
        db.create_all()

        # ── Demo user ──────────────────────────────────────────
        if not User.query.filter_by(email='demo@sales-analytics.com').first():
            u = User(
                username='demo',
                email='demo@sales-analytics.com',
                password_hash=bcrypt.generate_password_hash('demo1234').decode('utf-8'),
                role='admin'
            )
            db.session.add(u)
            db.session.flush()
            print('✓ Created demo user: demo@sales-analytics.com / demo1234')
        else:
            print('ℹ Demo user already exists, skipping')

        # ── Products ───────────────────────────────────────────
        products_data = [
            ('Laptop Pro X1',        'Electronics',  1299.00, 850.00),
            ('Wireless Headset',     'Electronics',   199.00,  90.00),
            ('Office Chair Ergon',   'Furniture',     449.00, 210.00),
            ('Standing Desk 60"',    'Furniture',     699.00, 380.00),
            ('Mechanical Keyboard',  'Electronics',   159.00,  65.00),
            ('27" 4K Monitor',       'Electronics',   549.00, 310.00),
            ('USB-C Hub 7-in-1',     'Accessories',    79.00,  28.00),
            ('Leather Notebook A5',  'Stationery',     24.00,   8.00),
            ('Noise-Cancel Earbuds', 'Electronics',   249.00, 110.00),
            ('Desk Lamp Smart',      'Accessories',    89.00,  35.00),
            ('Webcam 4K Pro',        'Electronics',   189.00,  80.00),
            ('Ergonomic Mouse',      'Accessories',    69.00,  25.00),
        ]

        products = []
        for name, cat, price, cost in products_data:
            p = Product.query.filter_by(name=name).first()
            if not p:
                p = Product(name=name, category=cat, unit_price=price, cost_price=cost)
                db.session.add(p)
            products.append(p)
        db.session.flush()
        print(f'✓ {len(products_data)} products ready')

        # ── Customers ──────────────────────────────────────────
        customers_data = [
            ('Acme Corp',          'North America', 'Enterprise'),
            ('TechStart Ltd',      'Europe',        'SMB'),
            ('Global Solutions',   'Asia Pacific',  'Enterprise'),
            ('Bright Minds Co',    'North America', 'SMB'),
            ('Cloud Nine Inc',     'Europe',        'Enterprise'),
            ('Swift Digital',      'Asia Pacific',  'SMB'),
            ('NovaTech Group',     'North America', 'Enterprise'),
            ('Stellar Systems',    'Middle East',   'Individual'),
            ('Peak Performance',   'Europe',        'SMB'),
            ('Fusion Labs',        'North America', 'SMB'),
            ('Infinity Works',     'Asia Pacific',  'Enterprise'),
            ('BlueSky Analytics',  'North America', 'Individual'),
        ]

        customers = []
        for name, region, segment in customers_data:
            c = Customer.query.filter_by(name=name).first()
            if not c:
                c = Customer(name=name, region=region, segment=segment)
                db.session.add(c)
            customers.append(c)
        db.session.flush()
        print(f'✓ {len(customers_data)} customers ready')

        # ── Sales ─────────────────────────────────────────────
        if Sale.query.count() >= 100:
            print('ℹ Sales data already exists, skipping')
            db.session.commit()
            print('\n✅ Seed complete!')
            print('   Login: demo@sales-analytics.com / demo1234')
            return

        today = date.today()
        start_date = today - timedelta(days=730)
        channels = ['Online', 'Retail', 'Wholesale', 'Partner']
        count = 0

        for _ in range(800):
            product = random.choice(products)
            customer = random.choice(customers)
            order_date = start_date + timedelta(days=random.randint(0, 730))
            qty = random.randint(1, 10)
            discount_pct = random.choice([0, 0, 0, 5, 10, 15])
            unit_price = float(product.unit_price)
            total = round(unit_price * qty * (1 - discount_pct / 100), 2)
            profit = round((unit_price - float(product.cost_price)) * qty * (1 - discount_pct / 100), 2)

            sale = Sale(
                product_id=product.id,
                customer_id=customer.id,
                order_date=order_date,
                quantity=qty,
                unit_price=unit_price,
                total_amount=total,
                discount=discount_pct,
                profit=profit,
                region=customer.region,
                sales_channel=random.choice(channels),
                status='completed'
            )
            db.session.add(sale)
            count += 1

            # Flush in batches to avoid memory buildup
            if count % 100 == 0:
                db.session.flush()

        db.session.commit()
        print(f'✓ Seeded {count} sales records (24 months of data)')

        print('\n✅ Seed complete!')
        print('   Login at http://localhost:5000')
        print('   Email:    demo@sales-analytics.com')
        print('   Password: demo1234')


if __name__ == '__main__':
    seed()