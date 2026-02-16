# Billing System

A billing system application built with **FastAPI**, **PostgreSQL 18**, **SQLAlchemy 2.0**, and **Pydantic v2**.

Generated using [fastapi-boilerplate-kit](https://pypi.org/project/fastapi-boilerplate-kit/).

## Features

1. **Product Management (CRUD)** — Full REST API for managing products (name, product ID, stock, price, tax %).
2. **Billing Form (Page 1)** — Enter customer email, add products dynamically, enter denominations and cash paid.
3. **Bill Generation (Page 2)** — Displays itemized bill with tax calculation, net price (rounded down), balance, and denomination breakdown.
4. **Async Email Invoice** — Sends invoice to customer email asynchronously using background tasks.
5. **Purchase History** — View all past purchases by customer email and drill into each bill's details.
6. **Seed Data** — Pre-populated products and denomination values.

## Prerequisites

- **Python 3.10+**
- **PostgreSQL 18** (running on localhost:5432)

## Setup Instructions

### 1. Create the PostgreSQL database

```sql
CREATE DATABASE billing_system;
```

Or the application will auto-create it on startup (requires `sqlalchemy-utils`).

### 2. Configure environment variables

Copy the example file and update with your values:

```bash
cp .env.example .env
```

Edit `.env` with your database credentials and (optionally) SMTP settings:

```env
# Database - PostgreSQL 18
DATABASE_NAME=postgres
DATABASE_USER=postgres
DATABASE_PASSWORD=your_db_password

# Email - set TRUE and add SMTP credentials to enable invoice emails
ENABLE_EMAIL=FALSE
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

> **Note:** Email sending is **disabled** by default (`ENABLE_EMAIL=FALSE`). Set `ENABLE_EMAIL=TRUE` and configure valid SMTP credentials to enable invoice emails.

### 3. Create & activate virtual environment

```bash
cd billing_system
python -m venv venv
```

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the server

```bash
python main.py
```

### 6. Access the application

| URL | Description |
|-----|-------------|
| http://localhost:8000/ | Billing Form (Page 1) |
| http://localhost:8000/purchases | Purchase History |
| http://localhost:8000/docs | Swagger API Documentation |
| http://localhost:8000/api/v1/products | Products REST API |

## API Endpoints

### Products CRUD (`/api/v1/products`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/products` | Create a new product |
| GET | `/api/v1/products` | List all products |
| GET | `/api/v1/products/{id}` | Get a product by ID |
| PATCH | `/api/v1/products/{id}` | Update a product |
| DELETE | `/api/v1/products/{id}` | Delete a product |

### Billing API (`/api/v1/billing`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/billing/{bill_id}` | Get bill details by ID |
| GET | `/api/v1/billing/purchases/{email}` | Get all purchases by email |

### Pages (HTML)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Billing form (Page 1) |
| POST | `/generate-bill` | Generate bill (Page 2) |
| GET | `/purchases` | Purchase history search |
| GET | `/purchases/{bill_id}` | Purchase detail view |

## Assumptions

1. Denominations available in the shop are: ₹500, ₹50, ₹20, ₹10, ₹5, ₹2, ₹1.
2. The net price is **rounded down** (floor) before calculating the balance.
3. Balance denomination breakdown uses a **greedy algorithm** considering available shop stock.
4. When a customer pays, their denomination counts are **added** to the shop's stock.
5. When balance is returned, those denominations are **deducted** from the shop's stock.
6. Email sending is **disabled** by default (`ENABLE_EMAIL=FALSE`). When enabled, if SMTP credentials are missing, the email is skipped with a warning log.

## Project Structure

```
billing_system/
├── main.py                          # Application entry point
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment template (copy to .env)
├── .gitignore
├── README.md
├── app/
│   ├── api/
│   │   ├── router.py                # Route aggregation
│   │   └── v1/
│   │       ├── products.py          # Products CRUD controller
│   │       ├── billing.py           # Billing API controller
│   │       └── pages.py             # HTML page routes
│   ├── core/
│   │   ├── config.py                # App settings (Pydantic)
│   │   └── constants.py             # Constants
│   ├── database/
│   │   ├── config.py                # DB connection settings
│   │   └── database.py              # Engine, session, Base
│   ├── models/
│   │   ├── base_model.py            # Abstract base model
│   │   ├── products.py              # Product model
│   │   ├── bills.py                 # Bill & BillItem models
│   │   └── denominations.py         # ShopDenomination model
│   ├── repositories/
│   │   ├── products.py              # Product DB operations
│   │   └── billing.py               # Bill & Denomination DB ops
│   ├── schemas/
│   │   ├── products.py              # Product Pydantic schemas
│   │   ├── billing.py               # Billing Pydantic schemas
│   │   └── commons/
│   │       ├── base_response.py     # Common response wrapper
│   │       ├── product_response.py  # Product response helpers
│   │       └── billing_response.py  # Billing response helpers
│   ├── seeds/
│   │   ├── products_seeder.py       # Seed products
│   │   └── denominations_seeder.py  # Seed denominations
│   ├── services/
│   │   ├── products.py              # Product business logic
│   │   ├── billing.py               # Billing calculations
│   │   └── email_service.py         # Async email sending
│   └── templates/
│       ├── base.html                # Base layout
│       ├── billing_form.html        # Page 1 - Billing form
│       ├── bill_result.html         # Page 2 - Bill result
│       ├── purchase_history.html    # Purchase search
│       └── purchase_detail.html     # Purchase detail view
└── utils/
    └── global_handlers/
        └── error_handler.py         # Global error handling
```
