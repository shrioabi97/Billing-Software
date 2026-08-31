# Product Management & Billing System

A simple **Product Management and Billing System** built using **FastAPI, SQLite, SQLAlchemy, and Jinja2**.

The application provides Product Master CRUD operations, billing calculation, dynamic product selection, tax calculation, stock management, denomination-based change calculation, invoice generation, and purchase history.

---

## 1. Technology Stack

* Python 3.x
* FastAPI
* Uvicorn
* SQLite
* SQLAlchemy
* Jinja2
* HTML / CSS / JavaScript
* Python Multipart
* Email Validator

---

## 2. Features

### Product Master

The application supports CRUD operations for products.

Product fields:

* Product ID
* Product Name
* Available Stock
* Unit Price
* Tax Percentage

Operations:

* Create Product
* View Products
* Update Product
* Delete Product

---

### Billing

The billing page provides:

* Customer Email
* Dynamic Product ID fields
* Dynamic Quantity fields
* Add New Product button
* Remove Product button
* Available Shop Denominations
* Customer Paid Amount
* Generate Bill button

---

### Billing Calculation

The system calculates:

```text
Product Price × Quantity = Subtotal
```

Tax:

```text
Subtotal × Tax Percentage / 100 = Tax Amount
```

Final amount:

```text
Subtotal + Tax = Grand Total
```

Customer balance:

```text
Paid Amount - Grand Total = Balance
```

---

### Stock Management

Before generating a bill, the application checks whether sufficient stock is available.

Example:

```text
Product Stock = 20

Customer Quantity = 5

Remaining Stock = 15
```

After successful billing, product stock is reduced automatically.

---

### Denomination Management

The system maintains available shop denominations.

Example:

```text
₹500
₹200
₹100
₹50
₹20
₹10
```

Each denomination has an available count.

Example:

```text
₹500 = 10
₹200 = 10
₹100 = 20
₹50  = 20
₹20  = 30
₹10  = 30
```

When change needs to be returned to the customer, the system calculates the denomination combination based on the available denominations.

Example:

```text
Balance = ₹820
```

Possible result:

```text
₹500 × 1
₹200 × 1
₹100 × 1
₹20  × 1

Total = ₹820
```

---

## 3. Project Structure

```text
D:\Product_management
│
├── db.sqlite3
├── manage.py
├── requirements.txt
├── README.md
│
├── venv
│
├── fast_api_app
│   │
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── utils.py
│   ├── create_tables.py
│   ├── seed_denominations.py
│   │
│   └── templates
│       ├── billing.html
│       └── invoice.html
│
└── products
    └── ...
```

---

# 4. Installation

## Step 1 – Clone or copy the project

Open Command Prompt / PowerShell.

Go to the project directory:

```bash
cd D:\Product_management
```

---

## Step 2 – Create Virtual Environment

If you don't already have one:

```bash
python -m venv venv
```

---

## Step 3 – Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

You should see:

```text
(venv) D:\Product_management>
```

---

# 5. Install Dependencies

Create a file:

```text
requirements.txt
```

Add:

```text
fastapi
uvicorn[standard]
sqlalchemy
jinja2
python-multipart
email-validator
```

Install all dependencies:

```bash
pip install -r requirements.txt
```

Alternatively, if the packages are already installed in the virtual environment:

```bash
pip freeze > requirements.txt
```

---

# 6. SQLite Database

This project uses SQLite.

Database:

```text
db.sqlite3
```

No PostgreSQL or MySQL installation is required.

The database connection is configured in:

```text
fast_api_app/database.py
```

Example:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker


DATABASE_URL = "sqlite:///./db.sqlite3"


engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


Base = declarative_base()


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
```

---

# 7. Create Database Tables

After setting up the application, create the required tables:

```bash
python -m fast_api_app.create_tables
```

Expected output:

```text
Billing tables created successfully.
```

The SQLite database will contain tables such as:

```text
products_product
purchases
purchase_items
denominations
```

---

# 8. Seed Denominations

Run:

```bash
python -m fast_api_app.seed_denominations
```

Expected output:

```text
Denominations seeded successfully.
```

Default denominations:

```text
₹500 → 10
₹200 → 10
₹100 → 20
₹50  → 20
₹20  → 30
₹10  → 30
```

---

# 9. Run FastAPI

From the project root:

```bash
uvicorn fast_api_app.main:app --reload
```

Expected output:

```text
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

---

# 10. Application URLs

## Home

```text
http://127.0.0.1:8000/
```

## Billing Page

```text
http://127.0.0.1:8000/billing
```

## Swagger API Documentation

```text
http://127.0.0.1:8000/docs
```

## ReDoc

```text
http://127.0.0.1:8000/redoc
```

---

# 11. Billing Workflow

The billing workflow is:

```text
Page 1
   │
   ├── Customer Email
   │
   ├── Product ID
   │
   ├── Quantity
   │
   ├── Add New Product
   │
   ├── Shop Denominations
   │
   └── Paid Amount
           │
           ▼
    Generate Bill
           │
           ▼
    Validate Product
           │
           ▼
     Check Stock
           │
           ▼
    Calculate Subtotal
           │
           ▼
      Calculate Tax
           │
           ▼
     Calculate Total
           │
           ▼
    Calculate Balance
           │
           ▼
 Calculate Denominations
           │
           ▼
     Save Purchase
           │
           ▼
    Reduce Product Stock
           │
           ▼
 Reduce Denomination Count
           │
           ▼
       Page 2
       Invoice
```

---

# 12. Page 1 – Billing

The billing page contains:

```text
Customer Email

[____________________________]


Products

Product ID       Quantity

[ P001 ]         [ 2 ] [Remove]

[ P002 ]         [ 3 ] [Remove]

[ + Add New ]


Available Denominations

₹500 [10]
₹200 [10]
₹100 [20]
₹50  [20]
₹20  [30]
₹10  [30]


Customer Paid Amount

[________________]


[ Generate Bill ]
```

---

# 13. Dynamic Products

Clicking:

```text
+ Add New
```

adds another product row dynamically.

Example:

```text
P001    2
P002    3
P003    1
```

The form sends multiple product IDs and quantities to FastAPI.

Example:

```text
product_id[] = P001
product_id[] = P002
product_id[] = P003

quantity[] = 2
quantity[] = 3
quantity[] = 1
```

FastAPI receives:

```python
product_id = [
    "P001",
    "P002",
    "P003"
]

quantity = [
    2,
    3,
    1
]
```

---

# 14. Billing Calculation Example

Suppose:

```text
Product:
P001

Price:
₹1000

Quantity:
2

Tax:
18%
```

Subtotal:

```text
1000 × 2
= ₹2000
```

Tax:

```text
2000 × 18 / 100
= ₹360
```

Grand Total:

```text
2000 + 360
= ₹2360
```

Customer pays:

```text
₹2500
```

Balance:

```text
2500 - 2360
= ₹140
```

The system then calculates the available denomination combination for ₹140.

---

# 15. Page 2 – Invoice

After generating the bill, the customer is shown an invoice containing:

```text
INVOICE

Customer Email:
customer@gmail.com

------------------------------------------

Product ID | Product | Qty | Price | Tax | Total

P001       | Laptop  |  2  | 50000 | 18% | 118000

------------------------------------------

Subtotal:       ₹100000

Tax:             ₹18000

Grand Total:    ₹118000

Paid Amount:    ₹120000

Balance:          ₹2000

------------------------------------------

Change Denominations

₹500 × 4
```

---

# 16. Purchase History

Previous purchases can be retrieved using the customer's email.

Example:

```text
GET /purchases?customer_email=customer@gmail.com
```

The application returns previous bills.

Example:

```text
Purchase ID    Date          Total

1001           31-Aug-2026   ₹2500
1002           31-Aug-2026   ₹5000
1003           31-Aug-2026   ₹3500
```

Selecting a purchase displays its purchased products.

Example:

```text
Purchase #1001

Customer:
customer@gmail.com

Products:

P001   Laptop     1
P002   Mouse      2
```

Purchase details can be retrieved using:

```text
GET /purchases/{purchase_id}
```

---

# 17. API Endpoints

## Product APIs

```text
POST   /products
GET    /products
GET    /products/{product_id}
PUT    /products/{product_id}
DELETE /products/{product_id}
```

---

## Billing APIs

```text
GET  /billing

POST /billing/generate-page
```

---

## Purchase APIs

```text
GET /purchases
GET /purchases/{purchase_id}
```

---

# 18. Background Email

After successful bill generation, the invoice can be sent to the customer's email in the background.

Concept:

```text
Generate Bill
     │
     ├── Save Purchase
     │
     ├── Show Invoice
     │
     └── Background Email
              │
              ▼
       Customer Email
```

FastAPI `BackgroundTasks` can be used for this functionality.

For a production application with high email volume, this can later be changed to:

```text
FastAPI
   ↓
Redis
   ↓
Celery
   ↓
Email Worker
```

---

# 19. Testing

## Start Server

```bash
uvicorn fast_api_app.main:app --reload
```

## Open Swagger

```text
http://127.0.0.1:8000/docs
```

## Open Billing

```text
http://127.0.0.1:8000/billing
```

---

# 20. Example Test Data

Create products such as:

```text
Product ID: P001
Name: Laptop
Stock: 10
Price: 50000
Tax: 18
```

```text
Product ID: P002
Name: Mouse
Stock: 20
Price: 500
Tax: 18
```

```text
Product ID: P003
Name: Keyboard
Stock: 15
Price: 1000
Tax: 18
```

---

# 21. Example Billing Test

Customer:

```text
customer@gmail.com
```

Products:

```text
P001 → 1
P002 → 2
```

Paid Amount:

```text
₹52000
```

Click:

```text
Generate Bill
```

The application should:

1. Find P001 and P002.
2. Check available stock.
3. Calculate product subtotal.
4. Calculate tax.
5. Calculate grand total.
6. Validate the customer's payment.
7. Calculate change.
8. Save the purchase.
9. Save purchase items.
10. Reduce product stock.
11. Reduce denomination count.
12. Display Page 2 invoice.
13. Send the invoice email in the background.

---

# 22. Common Errors

## Error: `Form is not defined`

Add:

```python
from fastapi import Form
```

---

## Error: `python-multipart`

Install:

```bash
pip install python-multipart
```

---

## Error: `templates is not defined`

Add:

```python
from fastapi.templating import Jinja2Templates
```

Then:

```python
templates = Jinja2Templates(
    directory="fast_api_app/templates"
)
```

---

## Error: `TemplateNotFound`

Verify:

```text
fast_api_app/
└── templates/
    └── billing.html
```

---

## Error: `uvicorn command not found`

Activate your virtual environment:

```bash
venv\Scripts\activate
```

Then:

```bash
pip install uvicorn
```

---

# 23. Stop the Server

Press:

```text
CTRL + C
```

---

# 24. Development Command Summary

Create virtual environment:

```bash
python -m venv venv
```

Activate:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create tables:

```bash
python -m fast_api_app.create_tables
```

Seed denominations:

```bash
python -m fast_api_app.seed_denominations
```

Run application:

```bash
uvicorn fast_api_app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/billing
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

---

# 25. Future Improvements

Possible production improvements:

* JWT Authentication
* Role-Based Access Control
* Proper email service
* Celery + Redis for background jobs
* Database transactions
* API validation
* Logging
* Error handling
* Unit testing
* Integration testing
* Docker
* PostgreSQL
* Pagination
* Search and filtering
* Invoice PDF generation
* Payment integration

---

## Author

Product Management & Billing System

Built using:

**Python + FastAPI + SQLite + SQLAlchemy + Jinja2**
