# Analytics-Ready Data Warehouse & KPI Dashboard

A full-stack analytics application: a Python ETL pipeline loads a raw
transactional CSV into a Postgres star-schema warehouse, a FastAPI service
exposes KPI endpoints backed by aggregate SQL, and a React (Vite + Tailwind
+ Recharts) dashboard visualizes the results with interactive filters.

## Architecture overview

```
Raw CSV ──▶ ETL (extract/clean/transform/load) ──▶ PostgreSQL (star schema)
                                                          │
                                                          ▼
                                              FastAPI (SQLAlchemy, aggregate SQL)
                                                          │
                                                          ▼
                                        React dashboard (Vite, Recharts, Tailwind)
```

- **backend/etl** — standalone pipeline, independent of the API process.
  Run it once (or on a schedule) to (re)populate the warehouse.
- **backend/api** — FastAPI routers and Pydantic response schemas. Pure
  read path: queries the warehouse, never writes to it.
- **backend/models** — SQLAlchemy engine/session setup and the shared
  star-schema ORM models used by both the ETL and API layers.
- **frontend** — a single-page dashboard that calls the API and renders
  summary cards + three charts, all reactive to a shared filter bar.

## Data warehouse schema (star schema)

One fact table, `fact_sales`, sits at the center and references four
dimension tables by surrogate key:

- **`fact_sales`** — one row per (invoice, product) line item.
  Measures: `quantity`, `unit_price`, `revenue`.
  Foreign keys: `customer_key`, `product_key`, `date_key`, `region_key`.
- **`dim_customer`** — one row per customer (`customer_id`, name, segment, country).
- **`dim_product`** — one row per product (`product_code`, name, category, unit cost).
- **`dim_date`** — one row per calendar day, with `date_key` as a `YYYYMMDD`
  integer surrogate key, plus year/month/quarter/day-of-week for easy grouping.
- **`dim_region`** — one row per country/region.

This shape (a wide fact table with narrow, denormalized dimensions) is
optimized for the kind of `GROUP BY` aggregate queries a KPI dashboard runs
constantly — total revenue by region, top N products, month-over-month
trends — without needing multi-table joins across transactional tables.

Indexes are defined on every foreign key column in `fact_sales`
(`ix_fact_customer_key`, `ix_fact_product_key`, `ix_fact_date_key`,
`ix_fact_region_key`) plus `invoice_no`, since those are exactly the columns
every KPI query filters or joins on.

## ETL pipeline

`backend/etl/run_pipeline.py` runs four steps in order:

1. **Extract** (`extract.py`) — reads the raw CSV (defaults to the Kaggle
   "Online Retail" column layout: `InvoiceNo, StockCode, Description,
   Quantity, InvoiceDate, UnitPrice, CustomerID, Country`).
2. **Clean & validate** (`clean.py`) — drops exact duplicates; rejects rows
   with a missing customer/product id, non-numeric or non-positive
   quantity/price, or an unparseable invoice date. Rejected rows are written
   to `etl_rejected_rows.csv` with a `reject_reason` column so the pipeline
   is auditable rather than silently dropping data.
3. **Transform** (`transform.py`) — reshapes the cleaned flat table into the
   five star-schema DataFrames described above, computing `revenue =
   quantity * unit_price` and resolving surrogate keys.
4. **Load** (`load.py`) — writes the dimension tables first, then the fact
   table, via `pandas.DataFrame.to_sql`.

### Running the ETL pipeline

```bash
cd backend
pip install -r requirements.txt
# with Postgres running (e.g. via docker compose up db) and .env configured:
python -m etl.run_pipeline /path/to/online_retail.csv
```

## API endpoints

All endpoints live under `/api/kpis` and accept optional query params
`start_date`, `end_date`, `region`, `category` (dates as `YYYY-MM-DD`).

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Liveness check |
| GET | `/api/kpis/summary` | Total revenue, orders, units sold, growth % |
| GET | `/api/kpis/revenue-by-region` | Revenue and order count grouped by region |
| GET | `/api/kpis/top-products` | Top N products by revenue (`?limit=`) |
| GET | `/api/kpis/monthly-trend` | Revenue and order count grouped by year/month |

Interactive API docs are available at `http://localhost:8000/docs` once the
API is running (FastAPI's built-in Swagger UI).

## Setup instructions

### Option A — Docker Compose (recommended)

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000 (docs at `/docs`)
- Frontend: http://localhost:4173
- Postgres: localhost:5432

Then, in a separate shell, run the ETL pipeline against the running `db`
service to populate the warehouse:

```bash
cd backend
pip install -r requirements.txt
DATABASE_URL=postgresql+psycopg2://warehouse:warehouse@localhost:5432/warehouse \
  python -m etl.run_pipeline /path/to/online_retail.csv
```

### Option B — Run services locally

```bash
# 1. Start Postgres (or use docker compose up db)
cp .env.example .env

# 2. Backend
cd backend
pip install -r requirements.txt
python -m etl.run_pipeline /path/to/online_retail.csv
uvicorn main:app --reload

# 3. Frontend (separate shell)
cd frontend
npm install
cp .env.example .env
npm run dev
```

### Running tests

```bash
cd backend
pip install -r requirements.txt
pytest -q
```

Tests cover the ETL cleaning/transform logic (deduplication, rejection
rules, star-schema shape) and the API endpoints (using an in-memory SQLite
database, so no live Postgres instance is required to run them).

## Dataset

Built against the Kaggle ["Online Retail"](https://www.kaggle.com/datasets/vijayuv/onlineretail)
dataset (a UK-based online retailer's transactions), or any CSV with the
same eight columns. Swap in a different transactional dataset by adjusting
`RAW_COLUMNS` in `backend/etl/extract.py` and the corresponding transform
logic in `backend/etl/transform.py`.

## Project structure

```
/backend
  /etl        extract.py, clean.py, transform.py, load.py, run_pipeline.py
  /api        kpis.py (routers), schemas.py (Pydantic models)
  /models     database.py (engine/session), schema.py (star-schema ORM)
  /tests      test_etl.py, test_api.py
  main.py     FastAPI app entrypoint
  Dockerfile
/frontend
  /src
    /api          client.js
    /components   FilterBar.jsx, SummaryCards.jsx, RevenueByRegionChart.jsx,
                   TopProductsChart.jsx, MonthlyTrendChart.jsx
    App.jsx, main.jsx, index.css
  Dockerfile
docker-compose.yml
.env.example
README.md
```
