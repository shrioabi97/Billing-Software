from fastapi import FastAPI, Depends, HTTPException, status,BackgroundTasks,Form
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from fastapi import Request
from .database import SessionLocal
from .models import (
    Product,
    Purchase,
    PurchaseItem,
    Denomination
)
from .schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)
from decimal import Decimal

app = FastAPI()

templates = Jinja2Templates(
    directory="fast_api_app/templates"
)

from .schemas import BillingRequest
from .utils import calculate_change


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

@app.get("/")
def home():

    return {
        "message": "Product Master API is running"
    }



# CREATE PRODUCT


@app.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
):

    # Check duplicate Product ID

    existing_product = (
        db.query(Product)
        .filter(
            Product.product_id == product.product_id
        )
        .first()
    )

    if existing_product:

        raise HTTPException(
            status_code=400,
            detail="Product ID already exists"
        )

    # Create product

    new_product = Product(
        product_id=product.product_id,
        name=product.name,
        available_stocks=product.available_stocks,
        price=product.price,
        tax_percentage=product.tax_percentage
    )

    db.add(new_product)

    db.commit()

    db.refresh(new_product)

    return new_product



# GET ALL PRODUCTS


@app.get(
    "/products",
    response_model=list[ProductResponse]
)
def get_products(
    db: Session = Depends(get_db)
):

    products = (
        db.query(Product)
        .order_by(Product.id.desc())
        .all()
    )

    return products



# GET SINGLE PRODUCT

@app.get(
    "/products/{product_id}",
    response_model=ProductResponse
)
def get_product(
    product_id: str,
    db: Session = Depends(get_db)
):

    product = (
        db.query(Product)
        .filter(
            Product.product_id == product_id
        )
        .first()
    )

    if not product:

        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product

# UPDATE PRODUCT

@app.put(
    "/products/{product_id}",
    response_model=ProductResponse
)
def update_product(
    product_id: str,
    product_data: ProductUpdate,
    db: Session = Depends(get_db)
):

    product = (
        db.query(Product)
        .filter(
            Product.product_id == product_id
        )
        .first()
    )

    if not product:

        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # Update only supplied fields

    if product_data.name is not None:

        product.name = product_data.name

    if product_data.available_stocks is not None:

        product.available_stocks = (
            product_data.available_stocks
        )

    if product_data.price is not None:

        product.price = product_data.price

    if product_data.tax_percentage is not None:

        product.tax_percentage = (
            product_data.tax_percentage
        )

    db.commit()

    db.refresh(product)

    return product



# DELETE PRODUCT

@app.delete(
    "/products/{product_id}"
)
def delete_product(
    product_id: str,
    db: Session = Depends(get_db)
):

    product = (
        db.query(Product)
        .filter(
            Product.product_id == product_id
        )
        .first()
    )

    if not product:

        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(product)

    db.commit()

    return {
        "message": "Product deleted successfully",
        "product_id": product_id
    }


@app.post("/billing/generate")
def generate_bill(
    billing: BillingRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    # -------------------------------------------------
    # 1. Validate products
    # -------------------------------------------------

    if not billing.products:

        raise HTTPException(
            status_code=400,
            detail="At least one product is required"
        )

    subtotal = Decimal("0.00")
    total_tax = Decimal("0.00")

    bill_items = []

    # -------------------------------------------------
    # 2. Process every product
    # -------------------------------------------------

    for item in billing.products:

        product = (
            db.query(Product)
            .filter(
                Product.product_id == item.product_id
            )
            .first()
        )

        if not product:

            raise HTTPException(
                status_code=404,
                detail=f"Product {item.product_id} not found"
            )

        # Stock validation

        if product.available_stocks < item.quantity:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"Insufficient stock for "
                    f"{product.product_id}. "
                    f"Available: "
                    f"{product.available_stocks}"
                )
            )

        # Product amount

        item_subtotal = (
            Decimal(str(product.price))
            * item.quantity
        )

        # Tax

        item_tax = (
            item_subtotal
            * Decimal(str(product.tax_percentage))
            / Decimal("100")
        )

        # Total

        item_total = (
            item_subtotal
            + item_tax
        )

        subtotal += item_subtotal
        total_tax += item_tax

        bill_items.append({
            "product": product,
            "quantity": item.quantity,
            "subtotal": item_subtotal,
            "tax": item_tax,
            "total": item_total
        })

    # -------------------------------------------------
    # 3. Calculate grand total
    # -------------------------------------------------

    grand_total = (
        subtotal + total_tax
    )

    paid_amount = billing.paid_amount

    # -------------------------------------------------
    # 4. Validate paid amount
    # -------------------------------------------------

    if paid_amount < grand_total:

        raise HTTPException(
            status_code=400,
            detail={
                "message": "Paid amount is insufficient",
                "total_amount": str(grand_total),
                "paid_amount": str(paid_amount),
                "required_amount": str(
                    grand_total - paid_amount
                )
            }
        )

    # -------------------------------------------------
    # 5. Calculate balance/change
    # -------------------------------------------------

    balance = (
        paid_amount - grand_total
    )

    # -------------------------------------------------
    # 6. Get shop denominations
    # -------------------------------------------------

    denominations = (
        db.query(Denomination)
        .order_by(
            Denomination.value.desc()
        )
        .all()
    )

    # -------------------------------------------------
    # 7. Calculate change denominations
    # -------------------------------------------------

    change_denominations = []

    if balance > 0:

        change_denominations = calculate_change(
            balance,
            denominations
        )

        if change_denominations is None:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Exact change cannot be provided "
                    "with available denominations"
                )
            )

    # -------------------------------------------------
    # 8. Save Purchase
    # -------------------------------------------------

    purchase = Purchase(
        customer_email=billing.customer_email,
        subtotal=subtotal,
        tax_amount=total_tax,
        total_amount=grand_total,
        paid_amount=paid_amount,
        balance_amount=balance
    )

    db.add(purchase)

    db.flush()

    # -------------------------------------------------
    # 9. Save Purchase Items + reduce stock
    # -------------------------------------------------

    for item in bill_items:

        product = item["product"]

        purchase_item = PurchaseItem(
            purchase_id=purchase.id,
            product_id=product.product_id,
            product_name=product.name,
            quantity=item["quantity"],
            unit_price=product.price,
            tax_percentage=product.tax_percentage,
            tax_amount=item["tax"],
            total_amount=item["total"]
        )

        db.add(purchase_item)

        # Reduce stock

        product.available_stocks -= (
            item["quantity"]
        )

    # -------------------------------------------------
    # 10. Reduce denomination stock
    # -------------------------------------------------

    for change in change_denominations:

        denomination = next(
            d for d in denominations
            if int(d.value) == change["value"]
        )

        denomination.available_count -= (
            change["count"]
        )

    # -------------------------------------------------
    # 11. Commit
    # -------------------------------------------------

    db.commit()

    db.refresh(purchase)

    # -------------------------------------------------
    # 12. Send email in background
    # -------------------------------------------------

    background_tasks.add_task(
        send_invoice_email,
        purchase.id,
        billing.customer_email
    )

    # -------------------------------------------------
    # 13. Return bill
    # -------------------------------------------------

    return {
        "message": "Bill generated successfully",

        "purchase_id": purchase.id,

        "customer_email": (
            billing.customer_email
        ),

        "items": [
            {
                "product_id": x["product"].product_id,
                "product_name": x["product"].name,
                "quantity": x["quantity"],
                "unit_price": str(
                    x["product"].price
                ),
                "tax_percentage": str(
                    x["product"].tax_percentage
                ),
                "tax_amount": str(
                    x["tax"]
                ),
                "total": str(
                    x["total"]
                )
            }
            for x in bill_items
        ],

        "subtotal": str(subtotal),

        "tax_amount": str(total_tax),

        "total_amount": str(grand_total),

        "paid_amount": str(paid_amount),

        "balance_amount": str(balance),

        "change_denominations": (
            change_denominations
        )
    }

def send_invoice_email(
    purchase_id: int,
    customer_email: str
):

    print(
        f"Sending invoice #{purchase_id} "
        f"to {customer_email}"
    )

@app.get("/billing")
def billing_page(
    request: Request,
    db: Session = Depends(get_db)
):

    denominations = (
        db.query(Denomination)
        .order_by(
            Denomination.value.desc()
        )
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="billing.html",
        context={
            "denominations": denominations
        }
    )

@app.post("/billing/generate-page")
async def generate_bill_page(
    request: Request,

    customer_email: str = Form(...),

    product_id: list[str] = Form(
        ...,
        alias="product_id[]"
    ),

    quantity: list[int] = Form(
        ...,
        alias="quantity[]"
    ),

    paid_amount: Decimal = Form(...),

    db: Session = Depends(get_db)
):

    print("Customer Email:", customer_email)
    print("Product IDs:", product_id)
    print("Quantities:", quantity)
    print("Paid Amount:", paid_amount)


    bill_items = []

    subtotal = Decimal("0.00")

    total_tax = Decimal("0.00")


    # -----------------------------------------
    # LOOP THROUGH PRODUCTS
    # -----------------------------------------

    for index in range(len(product_id)):

        current_product_id = product_id[index]

        current_quantity = quantity[index]


        # Get Product

        product = (
            db.query(Product)
            .filter(
                Product.product_id ==
                current_product_id
            )
            .first()
        )


        # Product Not Found

        if not product:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Product "
                    f"{current_product_id} "
                    f"not found"
                )
            )


        # Stock Validation

        if (
            product.available_stocks
            < current_quantity
        ):

            raise HTTPException(
                status_code=400,
                detail=(
                    f"Insufficient stock for "
                    f"{product.name}. "
                    f"Available stock: "
                    f"{product.available_stocks}"
                )
            )


        # -----------------------------------------
        # CALCULATE PRODUCT AMOUNT
        # -----------------------------------------

        unit_price = Decimal(
            str(product.price)
        )

        product_subtotal = (
            unit_price *
            current_quantity
        )


        # -----------------------------------------
        # CALCULATE TAX
        # -----------------------------------------

        tax_percentage = Decimal(
            str(product.tax_percentage)
        )

        tax_amount = (
            product_subtotal *
            tax_percentage /
            Decimal("100")
        )


        # -----------------------------------------
        # PRODUCT TOTAL
        # -----------------------------------------

        product_total = (
            product_subtotal +
            tax_amount
        )


        # Add to totals

        subtotal += product_subtotal

        total_tax += tax_amount


        # Save temporary bill item

        bill_items.append({

            "product_id":
                product.product_id,

            "product_name":
                product.name,

            "quantity":
                current_quantity,

            "unit_price":
                unit_price,

            "tax_percentage":
                tax_percentage,

            "tax_amount":
                tax_amount,

            "total":
                product_total
        })


    # -----------------------------------------
    # GRAND TOTAL
    # -----------------------------------------
    
    grand_total = (
        subtotal +
        total_tax
    )
   
    print("---",grand_total)

    # -----------------------------------------
    # PAID AMOUNT VALIDATION
    # -----------------------------------------

    if paid_amount < grand_total:

        raise HTTPException(
            status_code=400,
            detail=(
                "Paid amount is less than "
                "the total bill amount"
            )
        )


    # -----------------------------------------
    # BALANCE
    # -----------------------------------------

    balance_amount = (
        paid_amount -
        grand_total
    )


    # -----------------------------------------
    # RETURN PAGE 2
    # -----------------------------------------

    return templates.TemplateResponse(
        request=request,
        name="invoice.html",
        context={

            "customer_email":
                customer_email,

            "items":
                bill_items,

            "subtotal":
                subtotal,

            "total_tax":
                total_tax,

            "grand_total":
                grand_total,

            "paid_amount":
                paid_amount,

            "balance_amount":
                balance_amount

        }
    )


