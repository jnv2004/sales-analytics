from app import create_app, db
from app.models import User, Product, Customer, Sale, UploadedFile, AnalyticsReport, Transaction

app = create_app()


@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Product': Product,
        'Customer': Customer,
        'Sale': Sale,
        'UploadedFile': UploadedFile,
        'AnalyticsReport': AnalyticsReport,
        'Transaction': Transaction,
    }


@app.cli.command('seed-demo')
def seed_demo():
    """Seed the database with a demo user and synthetic sales data."""
    import random
    from datetime import date, timedelta
    from app import bcrypt

    # Demo user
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

    # Products
    products_data = [
        ('Laptop Pro X1', 'Electronics', 1299.00, 850.00),
        ('Wireless Headset', 'Electronics', 199.00, 90.00),
        ('Office Chair Ergon', 'Furniture', 449.00, 210.00),
        ('Standing Desk 60"', 'Furniture', 699.00, 380.00),
        ('Mechanical Keyboard', 'Electronics', 159.00, 65.00),
        ('27" 4K Monitor', 'Electronics', 549.00, 310.00),
        ('USB-C Hub 7-in-1', 'Accessories', 79.00, 28.00),
        ('Leather Notebook A5', 'Stationery', 24.00, 8.00),
        ('Noise-Cancel Earbuds', 'Electronics', 249.00, 110.00),
        ('Desk Lamp Smart', 'Accessories', 89.00, 35.00),
        ('Webcam 4K Pro', 'Electronics', 189.00, 80.00),
        ('Ergonomic Mouse', 'Accessories', 69.00, 25.00),
    ]

    products = []
    for name, cat, price, cost in products_data:
        p = Product.query.filter_by(name=name).first()
        if not p:
            p = Product(name=name, category=cat, unit_price=price, cost_price=cost)
            db.session.add(p)
        products.append(p)
    db.session.flush()

    # Customers
    customers_data = [
        ('Acme Corp', 'North America', 'Enterprise'),
        ('TechStart Ltd', 'Europe', 'SMB'),
        ('Global Solutions', 'Asia Pacific', 'Enterprise'),
        ('Bright Minds Co', 'North America', 'SMB'),
        ('Cloud Nine Inc', 'Europe', 'Enterprise'),
        ('Swift Digital', 'Asia Pacific', 'SMB'),
        ('NovaTech Group', 'North America', 'Enterprise'),
        ('Stellar Systems', 'Middle East', 'Individual'),
        ('Peak Performance', 'Europe', 'SMB'),
        ('Fusion Labs', 'North America', 'SMB'),
        ('Infinity Works', 'Asia Pacific', 'Enterprise'),
        ('BlueSky Analytics', 'North America', 'Individual'),
    ]

    customers = []
    for name, region, segment in customers_data:
        c = Customer.query.filter_by(name=name).first()
        if not c:
            c = Customer(name=name, region=region, segment=segment)
            db.session.add(c)
        customers.append(c)
    db.session.flush()

    # Sales (24 months of synthetic data)
    if Sale.query.count() < 100:
        today = date.today()
        start_date = today - timedelta(days=730)
        channels = ['Online', 'Retail', 'Wholesale', 'Partner']

        for _ in range(800):
            product = random.choice(products)
            customer = random.choice(customers)
            order_date = start_date + timedelta(days=random.randint(0, 730))
            qty = random.randint(1, 10)
            discount = round(random.choice([0, 0, 0, 5, 10, 15]) / 100, 2)
            unit_price = float(product.unit_price)
            total = round(unit_price * qty * (1 - discount), 2)
            profit = round((unit_price - float(product.cost_price)) * qty * (1 - discount), 2)

            sale = Sale(
                product_id=product.id,
                customer_id=customer.id,
                order_date=order_date,
                quantity=qty,
                unit_price=unit_price,
                total_amount=total,
                discount=discount * 100,
                profit=profit,
                region=customer.region,
                sales_channel=random.choice(channels),
                status='completed'
            )
            db.session.add(sale)

        db.session.commit()
        print(f'✓ Seeded 800 synthetic sales records over 24 months')
    else:
        print('ℹ Sales data already exists, skipping seed')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
