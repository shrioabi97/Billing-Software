from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    ForeignKey,
    DateTime
)

from sqlalchemy.orm import relationship
from datetime import datetime

from .database import Base


class Product(Base):

    __tablename__ = "products_product"

    id = Column(
        Integer,
        primary_key=True
    )

    product_id = Column(
        String(50),
        unique=True,
        nullable=False
    )

    name = Column(
        String(200),
        nullable=False
    )

    available_stocks = Column(
        Integer,
        nullable=False,
        default=0
    )

    price = Column(
        Numeric(10, 2),
        nullable=False
    )

    tax_percentage = Column(
        Numeric(5, 2),
        nullable=False,
        default=0
    )


# PURCHASE


class Purchase(Base):

    __tablename__ = "purchases"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    customer_email = Column(
        String(255),
        nullable=False,
        index=True
    )

    subtotal = Column(
        Numeric(12, 2),
        nullable=False
    )

    tax_amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    total_amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    paid_amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    balance_amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    items = relationship(
        "PurchaseItem",
        back_populates="purchase",
        cascade="all, delete-orphan"
    )


#Purchase Items


class PurchaseItem(Base):

    __tablename__ = "purchase_items"

    id = Column(
        Integer,
        primary_key=True
    )

    purchase_id = Column(
        Integer,
        ForeignKey("purchases.id"),
        nullable=False
    )

    product_id = Column(
        String(50),
        nullable=False
    )

    product_name = Column(
        String(200),
        nullable=False
    )

    quantity = Column(
        Integer,
        nullable=False
    )

    unit_price = Column(
        Numeric(10, 2),
        nullable=False
    )

    tax_percentage = Column(
        Numeric(5, 2),
        nullable=False
    )

    tax_amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    total_amount = Column(
        Numeric(12, 2),
        nullable=False
    )

    purchase = relationship(
        "Purchase",
        back_populates="items"
    )


#denomination


class Denomination(Base):

    __tablename__ = "denominations"

    id = Column(
        Integer,
        primary_key=True
    )

    value = Column(
        Numeric(10, 2),
        unique=True,
        nullable=False
    )

    available_count = Column(
        Integer,
        nullable=False,
        default=0
    )
