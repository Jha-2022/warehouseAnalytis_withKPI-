"""
KPI endpoints. Each route runs an aggregate SQL query against the star
schema, with optional filters (date range, region, product category).
"""
from datetime import date
from typing import Optional, List

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from models.database import get_db
from api.schemas import SummaryKPIs, RevenueByRegion, TopProduct, MonthlyTrendPoint

router = APIRouter(prefix="/api/kpis", tags=["kpis"])


def _date_key(d: date) -> int:
    return int(d.strftime("%Y%m%d"))


def _build_filters(start_date, end_date, region, category):
    """Returns (where_clause_sql, params_dict) shared across KPI queries."""
    clauses = []
    params = {}

    if start_date:
        clauses.append("d.date_key >= :start_key")
        params["start_key"] = _date_key(start_date)
    if end_date:
        clauses.append("d.date_key <= :end_key")
        params["end_key"] = _date_key(end_date)
    if region:
        clauses.append("r.region_name = :region")
        params["region"] = region
    if category:
        clauses.append("p.category = :category")
        params["category"] = category

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where_sql, params


@router.get("/summary", response_model=SummaryKPIs)
def summary(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    region: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    where_sql, params = _build_filters(start_date, end_date, region, category)
    sql = f"""
        SELECT
            COALESCE(SUM(f.revenue), 0) AS total_revenue,
            COUNT(DISTINCT f.invoice_no) AS total_orders,
            COALESCE(SUM(f.quantity), 0) AS total_quantity
        FROM fact_sales f
        JOIN dim_date d ON f.date_key = d.date_key
        JOIN dim_region r ON f.region_key = r.region_key
        JOIN dim_product p ON f.product_key = p.product_key
        {where_sql}
    """
    row = db.execute(text(sql), params).mappings().first()
    return SummaryKPIs(
        total_revenue=float(row["total_revenue"] or 0),
        total_orders=int(row["total_orders"] or 0),
        total_quantity=int(row["total_quantity"] or 0),
        growth_rate_pct=None,
    )


@router.get("/revenue-by-region", response_model=List[RevenueByRegion])
def revenue_by_region(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    where_sql, params = _build_filters(start_date, end_date, None, category)
    sql = f"""
        SELECT r.region_name AS region_name,
               COALESCE(SUM(f.revenue), 0) AS revenue,
               COUNT(DISTINCT f.invoice_no) AS order_count
        FROM fact_sales f
        JOIN dim_region r ON f.region_key = r.region_key
        JOIN dim_date d ON f.date_key = d.date_key
        JOIN dim_product p ON f.product_key = p.product_key
        {where_sql}
        GROUP BY r.region_name
        ORDER BY revenue DESC
    """
    rows = db.execute(text(sql), params).mappings().all()
    return [RevenueByRegion(**r) for r in rows]


@router.get("/top-products", response_model=List[TopProduct])
def top_products(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    region: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    where_sql, params = _build_filters(start_date, end_date, region, category)
    params["limit"] = limit
    sql = f"""
        SELECT p.product_name AS product_name,
               p.product_code AS product_code,
               COALESCE(SUM(f.revenue), 0) AS revenue,
               COALESCE(SUM(f.quantity), 0) AS quantity
        FROM fact_sales f
        JOIN dim_product p ON f.product_key = p.product_key
        JOIN dim_date d ON f.date_key = d.date_key
        JOIN dim_region r ON f.region_key = r.region_key
        {where_sql}
        GROUP BY p.product_name, p.product_code
        ORDER BY revenue DESC
        LIMIT :limit
    """
    rows = db.execute(text(sql), params).mappings().all()
    return [TopProduct(**r) for r in rows]


@router.get("/monthly-trend", response_model=List[MonthlyTrendPoint])
def monthly_trend(
    region: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    where_sql, params = _build_filters(None, None, region, category)
    sql = f"""
        SELECT d.year AS year,
               d.month AS month,
               COALESCE(SUM(f.revenue), 0) AS revenue,
               COUNT(DISTINCT f.invoice_no) AS order_count
        FROM fact_sales f
        JOIN dim_date d ON f.date_key = d.date_key
        JOIN dim_region r ON f.region_key = r.region_key
        JOIN dim_product p ON f.product_key = p.product_key
        {where_sql}
        GROUP BY d.year, d.month
        ORDER BY d.year, d.month
    """
    rows = db.execute(text(sql), params).mappings().all()
    return [MonthlyTrendPoint(**r) for r in rows]
