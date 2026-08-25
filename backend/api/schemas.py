from datetime import date
from typing import Optional
from pydantic import BaseModel


class SummaryKPIs(BaseModel):
    total_revenue: float
    total_orders: int
    total_quantity: int
    growth_rate_pct: Optional[float] = None


class RevenueByRegion(BaseModel):
    region_name: str
    revenue: float
    order_count: int


class TopProduct(BaseModel):
    product_name: str
    product_code: str
    revenue: float
    quantity: int


class MonthlyTrendPoint(BaseModel):
    year: int
    month: int
    revenue: float
    order_count: int


class FilterParams(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    region: Optional[str] = None
    category: Optional[str] = None
