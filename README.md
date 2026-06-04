A full-stack **Sales & Business Analytics Platform** built with Flask, PostgreSQL, and Chart.js. Upload sales datasets, automate cleaning, visualize KPIs, and surface revenue intelligence — all in a production-quality dark dashboard.

---

## Features

### Core Analytics
- **KPI Dashboard** — Total revenue, orders, profit, AOV, MoM growth
- **Revenue Trends** — Daily, monthly, yearly Chart.js line graphs
- **Top Products** — Revenue & units leaderboard with bar charts
- **Customer Analytics** — Segmentation, top buyers, regional breakdown
- **Category Analysis** — Revenue distribution by product category
- **Regional Performance** — Geographic revenue heat breakdown
- **Revenue Forecasting** — Linear regression ML model (scikit-learn)

### Data Management
- **File Upload** — Drag-and-drop CSV/Excel ingestion (up to 50MB)
- **Automated Cleaning Pipeline** — Deduplication, null handling, type normalization, invalid record removal
- **Cleaning Reports** — Per-upload audit: rows processed, duplicates removed, missing values handled
- **Upload History** — Track all ingested datasets with status and row counts

### System
- **JWT Authentication** — Register, login, token refresh, logout
- **Role-based Access** — Admin and user roles
- **Admin Panel** — User management, file oversight, platform stats
- **REST API** — 20+ documented endpoints with JSON responses
- **CSV Export** — Download analytics data as CSV

### Tech Highlights
- **Flask + SQLAlchemy ORM** with normalized relational schema
- **Pandas pipeline** for data cleaning and ingestion
- **PostgreSQL** with indexed columns for fast analytics queries 
- **Chart.js 4** dark-themed interactive charts
- **Responsive CSS** — works on desktop and tablet

---


## Architecture

```
sales-analytics/
│
├── app/
│   ├── __init__.py          # App factory, extension init, blueprint registration
│   ├── models/
│   │   └── __init__.py      # SQLAlchemy models: User, Product, Customer, Sale,
│   │                        #   Transaction, UploadedFile, AnalyticsReport
│   ├── auth/
│   │   └── routes.py        # /api/auth/* — register, login, refresh, logout, /me
│   ├── routes/
│   │   ├── main.py          # HTML page routes (serve Jinja2 templates)
│   │   ├── sales.py         # /api/sales/* — list, upload, summary, delete
│   │   ├── analytics.py     # /api/analytics/* — revenue, products, customers, forecast, export
│   │   ├── dashboard.py     # /api/dashboard/kpis — combined dashboard payload
│   │   └── admin.py         # /api/admin/* — users, files (admin-only)
│   ├── services/
│   │   ├── cleaning.py      # DataCleaningPipeline — full Pandas preprocessing
│   │   └── upload.py        # File save, process_file, DataFrame ingestion
│   ├── analytics/
│   │   └── engine.py        # AnalyticsEngine — all KPI/trend/forecast calculations
│   ├── templates/
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard.html
│   │   ├── upload.html
│   │   ├── analytics.html
│   │   ├── admin.html
│   │   └── partials/sidebar.html
│   └── static/
│       ├── css/main.css     # Full dark-theme CSS (1000+ lines)
│       └── js/
│           ├── api.js       # Fetch wrapper with auth + toast helpers
│           └── charts.js    # Chart.js shared defaults
│
├── migrations/
│   └── initial_migration.py # Alembic schema migration
├── uploads/                 # Uploaded files (git-ignored)
├── config.py                # Dev/prod/test config classes
├── run.py                   # App entry point + CLI seed command
├── requirements.txt
├── .env.example
└── sample_data.csv          # 30-row test dataset for upload testing
```

---

## Quick Start (Local)

### Prerequisites
- Python 3.11+
- PostgreSQL 14+
- pip

### 1. Clone & install

```bash
git clone https://github.com/jnv2004/sales-analytics.git
cd sales-analytics

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set DATABASE_URL, SECRET_KEY, JWT_SECRET_KEY
```

### 3. Create database & run migrations

```bash
# Create PostgreSQL database first:
# psql -U postgres -c "CREATE DATABASE sales_analytics_dev;"

flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 4. Seed demo data

```bash
flask seed-demo
# Creates: demo@sales-analytics.com / demo1234 (admin)
# Seeds: 800 synthetic sales records across 24 months
```

### 5. Run

```bash
python run.py
# → http://localhost:5000
```

---

## API Reference

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login → returns JWT tokens |
| POST | `/api/auth/refresh` | Refresh access token |
| POST | `/api/auth/logout` | Revoke token |
| GET  | `/api/auth/me` | Get current user |
| PUT  | `/api/auth/change-password` | Update password |

### Sales

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/sales/` | Paginated sales list |
| POST | `/api/sales/upload` | Upload CSV/Excel file |
| GET | `/api/sales/summary` | Aggregated sales summary |
| GET | `/api/sales/uploads` | List uploaded files |
| DELETE | `/api/sales/uploads/<id>` | Delete upload + data |

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/revenue` | Revenue trend (`?period=monthly\|daily\|yearly`) |
| GET | `/api/analytics/top-products` | Best-selling products |
| GET | `/api/analytics/top-customers` | Top customers by spend |
| GET | `/api/analytics/customer-insights` | Segmentation + regional |
| GET | `/api/analytics/categories` | Revenue by category |
| GET | `/api/analytics/regions` | Revenue by region |
| GET | `/api/analytics/forecast` | Historical + ML forecast |
| GET | `/api/analytics/export` | Export CSV (`?type=revenue\|products\|customers`) |

### Dashboard

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/dashboard/kpis` | Full dashboard payload (KPIs + all charts data) |

### Admin (admin role required)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/stats` | Platform statistics |
| GET | `/api/admin/users` | List all users |
| PUT | `/api/admin/users/<id>` | Update user role/status |
| GET | `/api/admin/files` | List all uploads |
| DELETE | `/api/admin/files/<id>` | Delete file + sales data |

### Query Parameters (filters)

All analytics endpoints accept:
- `start_date` — ISO date string e.g. `2024-01-01`
- `end_date` — ISO date string
- `region` — Region name
- `category` — Product category

---

## Database Schema

```
users ──────────────────────────────────────────────────┐
  id, username, email, password_hash, role, is_active    │
  created_at, last_login                                 │
                                                         │
uploaded_files ─────────────────────────────────────────┤
  id, user_id (FK→users), filename, original_filename    │
  file_size, file_type, status, rows_processed           │
  rows_cleaned, error_message, cleaning_report, upload_date│
                                                         │
products                   customers                     │
  id, name, category         id, name, email             │
  sku, unit_price, cost      phone, region, segment      │
  description, region        total_purchases             │
       │                            │                    │
       └──────────┬─────────────────┘                    │
                  ▼                                       │
               sales ──────────────────────────────────── ┘
                 id, product_id (FK), customer_id (FK)
                 uploaded_file_id (FK), order_date
                 quantity, unit_price, total_amount
                 discount, profit, region, sales_channel, status
                  │
                  ▼
            transactions
              id, sale_id (FK), transaction_date
              amount, payment_method, status, reference_number

analytics_reports
  id, user_id (FK), report_type, title, data (JSON), parameters (JSON)
```

---

## Data Cleaning Pipeline

The `DataCleaningPipeline` in `app/services/cleaning.py` automatically:

1. **Column standardization** — lowercase, strip special chars, map aliases (`date` → `order_date`, `qty` → `quantity`, etc.)
2. **Duplicate removal** — exact row deduplication
3. **Missing value handling** — median imputation for numerics, `"Unknown"` for categoricals
4. **Date conversion** — auto-detect and parse date columns
5. **Numeric cleaning** — strip currency symbols (`$`, `€`, `£`), convert to float
6. **Categorical normalization** — title-case product names, customer names, regions
7. **Invalid record removal** — negative prices, zero quantities, future dates
8. **Computed column derivation** — auto-calculate `total_amount` if missing (`unit_price × quantity`)

Produces a cleaning report with: `original_rows`, `final_rows`, `duplicates_removed`, `missing_values_handled`, `invalid_records_removed`.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, Flask 3.0, Flask-RESTful |
| Auth | Flask-JWT-Extended, Flask-Bcrypt |
| Database | PostgreSQL 15, SQLAlchemy ORM, Flask-Migrate (Alembic) |
| Analytics | Pandas, NumPy, scikit-learn |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Charts | Chart.js 4 |
| Fonts | Syne (headers), DM Sans (body) |
| Rate Limiting | Flask-Limiter |
| CORS | Flask-CORS |

---
