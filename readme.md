# Billing Software – FastAPI

A simple billing management application developed using **Python, FastAPI, SQLite, SQLAlchemy, Jinja2, HTML, CSS, and JavaScript**.

The application manages products, creates customer bills, calculates taxes and balances, handles shop denominations, and provides invoice and purchase history functionality.

---

## 1. Project Overview

The Billing Software is designed to provide a simple solution for managing products and generating customer bills.

### Main Features

* Product Master CRUD
* Product stock management
* Product price and tax configuration
* Customer email collection
* Dynamic product selection while creating a bill
* Quantity management
* Tax calculation
* Paid amount calculation
* Balance/change calculation
* Denomination-based change calculation
* Invoice generation
* Purchase history
* Customer-wise previous purchase details
* SQLite database
* REST API using FastAPI
* HTML pages using Jinja2 templates
* Background email processing

---

# 2. Technology Stack

| Technology   | Purpose                      |
| ------------ | ---------------------------- |
| Python       | Backend programming language |
| FastAPI      | REST API framework           |
| SQLAlchemy   | ORM / Database interaction   |
| SQLite       | Database                     |
| Jinja2       | HTML template rendering      |
| HTML5        | UI                           |
| CSS3         | Styling                      |
| JavaScript   | Dynamic product rows         |
| Uvicorn      | ASGI server                  |
| Git / GitHub | Version control              |

---

# 3. Project Structure

```text
Billing-Software/
│
├── fast_api_app/
│   │
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   │
│   └── templates/
│       ├── billing.html
│       ├── invoice.html
│       └── purchases.html
│
├── requirements.txt
├── .gitignore
├── README.md
└── db.sqlite3
```

> `db.sqlite3` can be excluded from Git using `.gitignore` if the database is intended to be created locally.

---

# 4. Database Design

The application uses SQLite with SQLAlchemy.

## Product Table

Stores the product master information.

| Field            | Description               |
| ---------------- | ------------------------- |
| id               | Primary key               |
| product_id       | Unique product identifier |
| name             | Product name              |
| available_stocks | Available stock quantity  |
| price            | Unit price                |
| tax_percentage   | Tax percentage            |

Example:

```text
Product ID: P001
Name: Laptop
Available Stock: 10
Price: 50000
Tax: 18%
```

---

## Purchase Table

Stores the main purchase/billing information.

Example fields:

```text
id
customer_email
subtotal
tax_amount
grand_total
paid_amount
balance_amount
created_at
```

---

## Purchase Item Table

Stores individual products purchased in a bill.

Example fields:

```text
id
purchase_id
product_id
quantity
unit_price
tax_percentage
tax_amount
total_amount
```

This provides a relationship between the purchase and purchased products.

---

## Denomination Table

Stores the currency denominations available in the shop.

Example:

```text
500
200
100
50
20
10
```

The denomination count represents how many notes/coins are currently available in the shop.

---

# 5. Application Flow

The overall billing flow is:

```text
Customer
   |
   v
Billing Page
   |
   +---- Customer Email
   |
   +---- Product ID
   |
   +---- Quantity
   |
   +---- Add New Product
   |
   +---- Shop Denominations
   |
   +---- Paid Amount
   |
   v
Generate Bill
   |
   v
Validate Product
   |
   v
Validate Stock
   |
   v
Calculate Product Amount
   |
   v
Calculate Tax
   |
   v
Calculate Grand Total
   |
   v
Calculate Balance
   |
   v
Calculate Change Denominations
   |
   v
Save Purchase
   |
   v
Update Product Stock
   |
   v
Display Invoice
   |
   v
Send Invoice Email
```

---

# 6. Page 1 – Billing

The billing page provides the following fields:

### Customer Email

The customer email is collected for sending the invoice.

Example:

```text
Customer Email:
customer@gmail.com
```

### Products

The user can dynamically add multiple products.

Example:

```text
Product ID     Quantity

P001           2
P002           3
P003           1
```

The **Add New** button dynamically creates another product and quantity row using JavaScript.

### Paid Amount

The amount paid by the customer is entered.

Example:

```text
Paid Amount:
₹ 10,000
```

### Denominations

The application displays the denominations available in the shop and their counts.

Example:

```text
₹500    10
₹200    10
₹100    20
₹50     20
₹20     30
₹10     30
```

---

# 7. Billing Calculation

For each product:

```text
Product Amount = Unit Price × Quantity
```

Tax is calculated as:

```text
Tax Amount =
Product Amount × Tax Percentage / 100
```

Total product amount:

```text
Product Total =
Product Amount + Tax Amount
```

The final bill:

```text
Subtotal = Sum of Product Amounts

Total Tax = Sum of Tax Amounts

Grand Total = Subtotal + Total Tax
```

Balance:

```text
Balance =
Paid Amount - Grand Total
```

If the paid amount is less than the grand total, the application rejects the transaction.

---

# 8. Denomination Calculation

The application calculates the change that needs to be returned to the customer based on the denominations available in the shop.

Example:

```text
Bill Amount     = ₹780
Paid Amount     = ₹1,000

Balance        = ₹220
```

Available denominations:

```text
₹200
₹100
₹50
₹20
₹10
```

The application calculates a valid combination based on the available denomination counts.

Example:

```text
₹200 × 1
₹20  × 1
```

Total:

```text
₹220
```

The denomination inventory is then updated accordingly.

---

# 9. Page 2 – Invoice

After clicking **Generate Bill**, the application displays the invoice.

Example:

```text
-----------------------------------------
              INVOICE
-----------------------------------------

Customer:
customer@gmail.com

Product     Qty    Price     Tax     Total

P001         2     1000      180     2180
P002         1      500       90      590

-----------------------------------------

Subtotal                         ₹2500
Total Tax                         ₹270
Grand Total                      ₹2770

Paid Amount                      ₹3000

Balance                           ₹230

-----------------------------------------
```

---

# 10. Product CRUD API

The Product Master provides CRUD functionality.

### Create Product

```http
POST /products
```

Example request:

```json
{
    "product_id": "P001",
    "name": "Laptop",
    "available_stocks": 10,
    "price": 50000,
    "tax_percentage": 18
}
```

### Get Products

```http
GET /products
```

### Get Product

```http
GET /products/{product_id}
```

### Update Product

```http
PUT /products/{product_id}
```

### Delete Product

```http
DELETE /products/{product_id}
```

---

# 11. Billing API

### Billing Page

```http
GET /billing
```

Displays the billing form.

### Generate Bill

```http
POST /billing/generate-page
```

The API receives:

```text
Customer Email
Product IDs
Quantities
Denomination Counts
Paid Amount
```

It validates the data and generates the invoice.

---

# 12. Form Data Handling

The billing form supports multiple products.

Example submitted data:

```text
customer_email = customer@gmail.com

product_id[] = P001
quantity[] = 2

product_id[] = P002
quantity[] = 3

paid_amount = 10000
```

FastAPI receives the products as lists:

```python
product_id: list[str]
quantity: list[int]
```

This allows any number of products to be included in a single bill.

---

# 13. Validation

The application performs validation before generating a bill.

### Product Validation

Checks whether the product exists.

```text
Product not found
```

if the Product ID is invalid.

### Stock Validation

Checks whether sufficient stock is available.

Example:

```text
Available Stock: 5
Requested Quantity: 10
```

The transaction is rejected.

### Payment Validation

The application verifies:

```text
Paid Amount >= Grand Total
```

If not:

```text
Paid amount is less than total bill amount
```

---

# 14. Stock Management

After a successful purchase, the product stock is reduced.

Example:

```text
Initial Stock = 20

Purchased = 5

Remaining Stock = 15
```

The stock update and purchase creation should be performed within a database transaction to maintain data consistency.

---

# 15. Purchase History

The application provides an option to view previous purchases.

Users can search using the customer email.

Example:

```text
Customer Email:
customer@gmail.com
```

The application lists previous purchases:

```text
Purchase ID    Date          Total

1001           2026-08-25    ₹2500
1002           2026-08-27    ₹3200
1003           2026-08-30    ₹1800
```

Selecting a purchase displays the purchased products.

---

# 16. Email Notification

After successfully generating the bill, the invoice can be sent to the customer's email.

Email processing is designed to run as a background task so that the billing request does not have to wait for the email operation to complete.

Conceptually:

```text
Generate Bill
     |
     +---- Save Purchase
     |
     +---- Generate Invoice
     |
     +---- Return Response
     |
     +---- Background Email Task
```

This improves API response time.

---

# 17. Installation

## Step 1 – Clone Repository

```bash
git clone https://github.com/shrioabi97/Billing-Software.git
```

Go to the project:

```bash
cd Billing-Software
```

---

# 18. Create Virtual Environment

Windows:

```bash
python -m venv venv
```

Activate:

```bash
venv\Scripts\activate
```

---

# 19. Install Dependencies

```bash
pip install -r requirements.txt
```

If `requirements.txt` is not available:

```bash
pip install fastapi uvicorn sqlalchemy jinja2 python-multipart
```

---

# 20. Run Application

Run:

```bash
uvicorn fast_api_app.main:app --reload
```

The application will start at:

```text
http://127.0.0.1:8000
```

---

# 21. Open Billing Page

Open:

```text
http://127.0.0.1:8000/billing
```

---

# 22. FastAPI Swagger Documentation

FastAPI automatically provides API documentation.

Open:

```text
http://127.0.0.1:8000/docs
```

This provides an interactive Swagger UI where Product APIs can be tested.

Alternative documentation:

```text
http://127.0.0.1:8000/redoc
```

---

# 23. SQLite Database

The application uses SQLite, so PostgreSQL or MySQL is not required.

Typical database configuration:

```python
DATABASE_URL = "sqlite:///./db.sqlite3"
```

SQLAlchemy connects to the SQLite database using:

```python
create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)
```

---

# 24. Error Handling

The API returns appropriate HTTP status codes.

Examples:

```text
200 - Successful request
201 - Resource created
400 - Invalid request
404 - Resource not found
500 - Internal server error
```

Example:

```json
{
    "detail": "Product P999 not found"
}
```

---

# 25. Security Considerations

The application follows basic API security practices such as:

* Input validation
* SQLAlchemy ORM to reduce SQL injection risks
* Server-side validation
* Product and stock validation
* Email validation
* Controlled database operations

For production deployment, additional authentication, authorization, HTTPS, rate limiting, secrets management, and monitoring should be added.

---

# 26. Performance Considerations

The application can be extended for higher traffic using:

* Database indexing
* Redis caching
* Background workers
* Async processing
* Connection pooling
* API pagination
* Rate limiting
* Load balancing
* Horizontal scaling

For email processing, background tasks prevent email delivery from blocking the billing response.

---

# 27. Future Enhancements

Possible future improvements:

* JWT authentication
* Role-based access control
* Admin dashboard
* PDF invoice generation
* Payment gateway integration
* Redis caching
* Celery background workers
* Docker deployment
* PostgreSQL support
* Automated tests
* CI/CD pipeline
* Audit logs
* Sales reports
* Customer dashboard

---

# 28. Interview Discussion Points

The following are the key technical areas demonstrated by this project:

### Backend

* FastAPI
* REST API design
* Request validation
* Dependency Injection
* Background tasks
* Exception handling

### Database

* SQLite
* SQLAlchemy ORM
* Relationships
* Transactions
* CRUD operations
* Stock management

### Frontend

* Jinja2 templates
* HTML
* CSS
* JavaScript
* Dynamic form fields

### Business Logic

* Product pricing
* Tax calculation
* Billing calculation
* Payment validation
* Change calculation
* Denomination management

### Software Engineering

* Separation of concerns
* Input validation
* Database transactions
* Error handling
* Version control using Git
* API documentation

---

# 29. Author

**Developer:** Shrioabi97

**Project:** Billing Software

**Backend:** Python / FastAPI

**Database:** SQLite

**Repository:**

https://github.com/shrioabi97/Billing-Software
