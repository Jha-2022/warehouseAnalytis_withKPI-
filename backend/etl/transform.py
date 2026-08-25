"""
Transform step: reshape the cleaned flat DataFrame into star-schema-ready
tables (dim_customer, dim_product, dim_date, dim_region, fact_sales) as
Pandas DataFrames, ready to be loaded into Postgres.
"""
import pandas as pd


def _build_dim_customer(df: pd.DataFrame) -> pd.DataFrame:
    dim = df[["CustomerID", "Country"]].drop_duplicates(subset=["CustomerID"]).copy()
    dim = dim.rename(columns={"CustomerID": "customer_id", "Country": "country"})
    dim["customer_name"] = "Customer " + dim["customer_id"]
    dim["segment"] = "Standard"
    dim = dim.reset_index(drop=True)
    dim.insert(0, "customer_key", dim.index + 1)
    return dim[["customer_key", "customer_id", "customer_name", "segment", "country"]]


def _build_dim_product(df: pd.DataFrame) -> pd.DataFrame:
    dim = df[["StockCode", "Description"]].drop_duplicates(subset=["StockCode"]).copy()
    dim = dim.rename(columns={"StockCode": "product_code", "Description": "product_name"})
    dim["category"] = "General"
    dim["unit_cost"] = 0.0
    dim = dim.reset_index(drop=True)
    dim.insert(0, "product_key", dim.index + 1)
    return dim[["product_key", "product_code", "product_name", "category", "unit_cost"]]


def _build_dim_region(df: pd.DataFrame) -> pd.DataFrame:
    dim = df[["Country"]].drop_duplicates().copy()
    dim = dim.rename(columns={"Country": "region_name"})
    dim["country"] = dim["region_name"]
    dim["sub_region"] = "N/A"
    dim = dim.reset_index(drop=True)
    dim.insert(0, "region_key", dim.index + 1)
    return dim[["region_key", "region_name", "country", "sub_region"]]


def _build_dim_date(df: pd.DataFrame) -> pd.DataFrame:
    dates = pd.to_datetime(df["InvoiceDate"]).dt.normalize().drop_duplicates().sort_values()
    dim = pd.DataFrame({"full_date": dates})
    dim["date_key"] = dim["full_date"].dt.strftime("%Y%m%d").astype(int)
    dim["day"] = dim["full_date"].dt.day
    dim["month"] = dim["full_date"].dt.month
    dim["quarter"] = dim["full_date"].dt.quarter
    dim["year"] = dim["full_date"].dt.year
    dim["day_of_week"] = dim["full_date"].dt.day_name()
    dim["is_weekend"] = dim["full_date"].dt.dayofweek.isin([5, 6]).astype(int)
    return dim[["date_key", "full_date", "day", "month", "quarter", "year", "day_of_week", "is_weekend"]].reset_index(drop=True)


def transform(df: pd.DataFrame) -> dict:
    """Returns a dict of {table_name: DataFrame} for all star-schema tables."""
    dim_customer = _build_dim_customer(df)
    dim_product = _build_dim_product(df)
    dim_region = _build_dim_region(df)
    dim_date = _build_dim_date(df)

    fact = df.copy()
    fact["revenue"] = fact["Quantity"] * fact["UnitPrice"]
    fact["invoice_date_norm"] = pd.to_datetime(fact["InvoiceDate"]).dt.normalize()
    fact["date_key"] = fact["invoice_date_norm"].dt.strftime("%Y%m%d").astype(int)

    fact = fact.merge(dim_customer[["customer_key", "customer_id"]], left_on="CustomerID", right_on="customer_id")
    fact = fact.merge(dim_product[["product_key", "product_code"]], left_on="StockCode", right_on="product_code")
    fact = fact.merge(dim_region[["region_key", "region_name"]], left_on="Country", right_on="region_name")

    fact_sales = fact.rename(columns={"InvoiceNo": "invoice_no", "Quantity": "quantity", "UnitPrice": "unit_price"})
    fact_sales = fact_sales[
        ["invoice_no", "customer_key", "product_key", "date_key", "region_key", "quantity", "unit_price", "revenue"]
    ].drop_duplicates(subset=["invoice_no", "product_key"]).reset_index(drop=True)

    return {
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_region": dim_region,
        "dim_date": dim_date,
        "fact_sales": fact_sales,
    }
