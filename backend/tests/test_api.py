import datetime
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from models.database import Base, get_db
from models.schema import DimCustomer, DimProduct, DimDate, DimRegion, FactSales

# Use an isolated in-memory SQLite DB for API tests so they don't require
# a running Postgres instance. StaticPool keeps a single connection alive
# so the in-memory DB persists across requests within the test module.
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module", autouse=True)
def seed_database():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()

    customer = DimCustomer(customer_id="17850", customer_name="Customer 17850", segment="Standard", country="United Kingdom")
    product = DimProduct(product_code="85123A", product_name="WHITE MUG", category="Homeware", unit_cost=1.0)
    region = DimRegion(region_name="United Kingdom", country="United Kingdom", sub_region="N/A")
    d = datetime.date(2010, 12, 1)
    dim_date = DimDate(date_key=20101201, full_date=d, day=1, month=12, quarter=4, year=2010, day_of_week="Wednesday", is_weekend=0)

    session.add_all([customer, product, region, dim_date])
    session.commit()

    fact = FactSales(
        invoice_no="536365",
        customer_key=customer.customer_key,
        product_key=product.product_key,
        date_key=dim_date.date_key,
        region_key=region.region_key,
        quantity=6,
        unit_price=2.55,
        revenue=15.30,
    )
    session.add(fact)
    session.commit()
    session.close()

    yield

    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_summary_kpi():
    resp = client.get("/api/kpis/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_revenue"] == pytest.approx(15.30)
    assert data["total_orders"] == 1
    assert data["total_quantity"] == 6


def test_revenue_by_region():
    resp = client.get("/api/kpis/revenue-by-region")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["region_name"] == "United Kingdom"
    assert data[0]["revenue"] == pytest.approx(15.30)


def test_top_products():
    resp = client.get("/api/kpis/top-products?limit=5")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["product_code"] == "85123A"


def test_monthly_trend():
    resp = client.get("/api/kpis/monthly-trend")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["year"] == 2010
    assert data[0]["month"] == 12


def test_summary_kpi_with_filters_excludes_out_of_range():
    resp = client.get("/api/kpis/summary?start_date=2011-01-01")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_revenue"] == 0
    assert data["total_orders"] == 0
