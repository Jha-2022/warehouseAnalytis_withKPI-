"""
Extract step: read the raw transactional CSV (e.g. Kaggle "Online Retail" dataset)
into a Pandas DataFrame.

Expected raw columns (Online Retail dataset naming):
    InvoiceNo, StockCode, Description, Quantity, InvoiceDate,
    UnitPrice, CustomerID, Country
"""
import pandas as pd

RAW_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]


def extract_csv(path: str) -> pd.DataFrame:
    """Load the raw CSV into a DataFrame, tolerant of the common encodings
    the Online Retail dataset ships with."""
    try:
        df = pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="latin1")

    missing = set(RAW_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Raw CSV is missing expected columns: {sorted(missing)}")

    return df[RAW_COLUMNS].copy()
