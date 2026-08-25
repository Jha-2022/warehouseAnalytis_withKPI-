import pandas as pd
import pytest

from etl.clean import clean_and_validate
from etl.transform import transform


@pytest.fixture
def raw_df():
    return pd.DataFrame(
        {
            "InvoiceNo": ["536365", "536365", "536366", "536367", "536368", "536365"],
            "StockCode": ["85123A", "71053", "22752", None, "84406B", "85123A"],
            "Description": ["WHITE MUG", "WHITE METAL LANTERN", "SET 7 BABUSHKA", "BAD", "CRUISE SHIP", "WHITE MUG"],
            "Quantity": [6, 6, -2, 3, 0, 6],
            "InvoiceDate": ["2010-12-01 08:26", "2010-12-01 08:26", "not_a_date", "2010-12-01 08:34", "2010-12-01 08:35", "2010-12-01 08:26"],
            "UnitPrice": [2.55, 3.39, 7.65, 4.25, 5.95, 2.55],
            "CustomerID": [17850, 17850, 17850, 13047, None, 17850],
            "Country": ["United Kingdom", "United Kingdom", "United Kingdom", "United Kingdom", "France", "United Kingdom"],
        }
    )


def test_clean_and_validate_rejects_bad_rows(raw_df):
    result = clean_and_validate(raw_df)

    # Row 2 (index 2) has negative quantity AND a bad date -> rejected.
    # Row 3 (index 3) has null StockCode -> rejected.
    # Row 4 (index 4) has null CustomerID and zero quantity -> rejected.
    # Row 5 (index 5) is an exact duplicate of row 0, so it's dropped before
    # the reject-counting stage; summary() reflects post-dedup input rows.
    assert result.summary()["input_rows"] == 5
    assert len(result.clean_df) == 2  # only invoice 536365 (mug) and 536365 (lantern) survive
    assert len(result.rejected_df) >= 3
    assert (result.clean_df["Quantity"] > 0).all()
    assert (result.clean_df["UnitPrice"] > 0).all()
    assert result.clean_df["CustomerID"].notna().all()


def test_clean_and_validate_no_duplicates(raw_df):
    result = clean_and_validate(raw_df)
    # No duplicate (invoice, stockcode) pairs should remain in the clean set.
    dedup_key = result.clean_df[["InvoiceNo", "StockCode"]]
    assert not dedup_key.duplicated().any()


def test_transform_produces_star_schema(raw_df):
    cleaned = clean_and_validate(raw_df).clean_df
    tables = transform(cleaned)

    for name in ["dim_customer", "dim_product", "dim_region", "dim_date", "fact_sales"]:
        assert name in tables

    assert set(tables["fact_sales"].columns) == {
        "invoice_no", "customer_key", "product_key", "date_key", "region_key",
        "quantity", "unit_price", "revenue",
    }

    # revenue = quantity * unit_price
    fact = tables["fact_sales"]
    assert (fact["revenue"] == fact["quantity"] * fact["unit_price"]).all()

    # Every foreign key in fact_sales should resolve to a row in its dimension.
    assert set(fact["customer_key"]).issubset(set(tables["dim_customer"]["customer_key"]))
    assert set(fact["product_key"]).issubset(set(tables["dim_product"]["product_key"]))
    assert set(fact["region_key"]).issubset(set(tables["dim_region"]["region_key"]))
    assert set(fact["date_key"]).issubset(set(tables["dim_date"]["date_key"]))


def test_transform_dim_product_no_duplicates(raw_df):
    cleaned = clean_and_validate(raw_df).clean_df
    tables = transform(cleaned)
    assert not tables["dim_product"]["product_code"].duplicated().any()
