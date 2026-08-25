"""
Star-schema data model for the analytics warehouse.

fact_sales sits at the center, referencing four dimension tables:
dim_customer, dim_product, dim_date, dim_region.
"""
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    Date,
    ForeignKey,
    Index,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from models.database import Base


class DimCustomer(Base):
    __tablename__ = "dim_customer"

    customer_key = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String(32), unique=True, nullable=False, index=True)
    customer_name = Column(String(255))
    segment = Column(String(64))
    country = Column(String(64))

    sales = relationship("FactSales", back_populates="customer")


class DimProduct(Base):
    __tablename__ = "dim_product"

    product_key = Column(Integer, primary_key=True, autoincrement=True)
    product_code = Column(String(32), unique=True, nullable=False, index=True)
    product_name = Column(String(255))
    category = Column(String(128))
    unit_cost = Column(Numeric(12, 2))

    sales = relationship("FactSales", back_populates="product")


class DimDate(Base):
    __tablename__ = "dim_date"

    date_key = Column(Integer, primary_key=True)  # YYYYMMDD int surrogate key
    full_date = Column(Date, unique=True, nullable=False, index=True)
    day = Column(Integer)
    month = Column(Integer)
    quarter = Column(Integer)
    year = Column(Integer)
    day_of_week = Column(String(16))
    is_weekend = Column(Integer)  # 0/1

    sales = relationship("FactSales", back_populates="date")


class DimRegion(Base):
    __tablename__ = "dim_region"

    region_key = Column(Integer, primary_key=True, autoincrement=True)
    region_name = Column(String(128), unique=True, nullable=False)
    country = Column(String(64))
    sub_region = Column(String(128))

    sales = relationship("FactSales", back_populates="region")


class FactSales(Base):
    __tablename__ = "fact_sales"

    sales_key = Column(Integer, primary_key=True, autoincrement=True)
    invoice_no = Column(String(32), index=True)

    customer_key = Column(Integer, ForeignKey("dim_customer.customer_key"), nullable=False)
    product_key = Column(Integer, ForeignKey("dim_product.product_key"), nullable=False)
    date_key = Column(Integer, ForeignKey("dim_date.date_key"), nullable=False)
    region_key = Column(Integer, ForeignKey("dim_region.region_key"), nullable=False)

    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(12, 2), nullable=False)
    revenue = Column(Numeric(14, 2), nullable=False)

    customer = relationship("DimCustomer", back_populates="sales")
    product = relationship("DimProduct", back_populates="sales")
    date = relationship("DimDate", back_populates="sales")
    region = relationship("DimRegion", back_populates="sales")

    __table_args__ = (
        UniqueConstraint("invoice_no", "product_key", name="uq_invoice_product"),
        Index("ix_fact_customer_key", "customer_key"),
        Index("ix_fact_product_key", "product_key"),
        Index("ix_fact_date_key", "date_key"),
        Index("ix_fact_region_key", "region_key"),
    )
