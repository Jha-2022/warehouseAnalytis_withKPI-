"""
Clean & validate step: dedupe, handle nulls, fix types, and reject rows
that fail basic data-quality rules. Rejected rows are logged (not silently
dropped) so the pipeline is auditable.
"""
import logging
import pandas as pd

logger = logging.getLogger("etl.clean")
logger.setLevel(logging.INFO)


class CleanResult:
    def __init__(self, clean_df: pd.DataFrame, rejected_df: pd.DataFrame):
        self.clean_df = clean_df
        self.rejected_df = rejected_df

    def summary(self) -> dict:
        return {
            "input_rows": len(self.clean_df) + len(self.rejected_df),
            "clean_rows": len(self.clean_df),
            "rejected_rows": len(self.rejected_df),
        }


def clean_and_validate(df: pd.DataFrame) -> CleanResult:
    df = df.copy()
    rejected_frames = []

    # 1. Drop exact duplicate rows.
    before = len(df)
    df = df.drop_duplicates()
    logger.info("Dropped %d exact duplicate rows", before - len(df))

    # 2. Reject rows missing a CustomerID (can't attribute to dim_customer)
    #    or StockCode (can't attribute to dim_product).
    missing_keys_mask = df["CustomerID"].isna() | df["StockCode"].isna()
    rejected_frames.append(df[missing_keys_mask].assign(reject_reason="missing_customer_or_product_id"))
    df = df[~missing_keys_mask]

    # 3. Reject non-positive quantity or unit price (returns/cancellations
    #    and data-entry errors are out of scope for this simple pipeline).
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")

    bad_numeric_mask = df["Quantity"].isna() | df["UnitPrice"].isna()
    rejected_frames.append(df[bad_numeric_mask].assign(reject_reason="non_numeric_quantity_or_price"))
    df = df[~bad_numeric_mask]

    non_positive_mask = (df["Quantity"] <= 0) | (df["UnitPrice"] <= 0)
    rejected_frames.append(df[non_positive_mask].assign(reject_reason="non_positive_quantity_or_price"))
    df = df[~non_positive_mask]

    # 4. Parse InvoiceDate; reject unparseable dates.
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    bad_date_mask = df["InvoiceDate"].isna()
    rejected_frames.append(df[bad_date_mask].assign(reject_reason="unparseable_invoice_date"))
    df = df[~bad_date_mask]

    # 5. Normalize types/whitespace.
    df["CustomerID"] = df["CustomerID"].astype(int).astype(str)
    df["StockCode"] = df["StockCode"].astype(str).str.strip()
    df["Description"] = df["Description"].fillna("UNKNOWN").astype(str).str.strip()
    df["Country"] = df["Country"].fillna("UNKNOWN").astype(str).str.strip()
    df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()

    rejected_df = (
        pd.concat(rejected_frames, ignore_index=True) if rejected_frames else pd.DataFrame()
    )
    logger.info("Rejected %d rows total; %d rows passed cleaning", len(rejected_df), len(df))

    return CleanResult(clean_df=df.reset_index(drop=True), rejected_df=rejected_df.reset_index(drop=True))
