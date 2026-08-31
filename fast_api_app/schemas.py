from decimal import Decimal

from pydantic import BaseModel, Field, EmailStr


class ProductCreate(BaseModel):

    product_id: str = Field(
        min_length=1,
        max_length=50
    )

    name: str = Field(
        min_length=1,
        max_length=200
    )

    available_stocks: int = Field(
        ge=0
    )

    price: Decimal = Field(
        ge=0
    )

    tax_percentage: Decimal = Field(
        ge=0,
        le=100
    )


class ProductUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=200
    )

    available_stocks: int | None = Field(
        default=None,
        ge=0
    )

    price: Decimal | None = Field(
        default=None,
        ge=0
    )

    tax_percentage: Decimal | None = Field(
        default=None,
        ge=0,
        le=100
    )


class ProductResponse(BaseModel):

    id: int
    product_id: str
    name: str
    available_stocks: int
    price: Decimal
    tax_percentage: Decimal

    class Config:
        from_attributes = True


class BillingProduct(BaseModel):

    product_id: str

    quantity: int = Field(
        gt=0
    )


class BillingRequest(BaseModel):

    customer_email: EmailStr

    products: list[BillingProduct]

    paid_amount: Decimal = Field(
        ge=0
    )

    denominations: dict[str, int] = {}