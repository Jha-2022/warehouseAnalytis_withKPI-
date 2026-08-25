"""
Load step: write the transformed star-schema DataFrames into Postgres,
in dependency order (dimensions first, then the fact table).
"""
import logging
import pandas as pd
from sqlalchemy.engine import Engine

logger = logging.getLogger("etl.load")
logger.setLevel(logging.INFO)

LOAD_ORDER = ["dim_customer", "dim_product", "dim_region", "dim_date", "fact_sales"]


def load_to_warehouse(tables: dict, engine: Engine, if_exists: str = "append") -> None:
    for table_name in LOAD_ORDER:
        df = tables[table_name]
        df.to_sql(table_name, con=engine, if_exists=if_exists, index=False, method="multi", chunksize=1000)
        logger.info("Loaded %d rows into %s", len(df), table_name)
