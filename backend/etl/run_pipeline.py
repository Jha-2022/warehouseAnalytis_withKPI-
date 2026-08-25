"""
Entry point: run the full ETL pipeline end-to-end.

Usage:
    python -m etl.run_pipeline /path/to/online_retail.csv
"""
import logging
import sys

from models.database import Base, engine
from etl.extract import extract_csv
from etl.clean import clean_and_validate
from etl.transform import transform
from etl.load import load_to_warehouse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("etl.pipeline")


def run(csv_path: str) -> None:
    logger.info("Creating tables if they do not exist")
    Base.metadata.create_all(bind=engine)

    logger.info("Extracting raw data from %s", csv_path)
    raw_df = extract_csv(csv_path)

    logger.info("Cleaning and validating %d raw rows", len(raw_df))
    result = clean_and_validate(raw_df)
    logger.info("Clean summary: %s", result.summary())

    if len(result.rejected_df) > 0:
        rejected_path = "etl_rejected_rows.csv"
        result.rejected_df.to_csv(rejected_path, index=False)
        logger.warning("Wrote %d rejected rows to %s", len(result.rejected_df), rejected_path)

    logger.info("Transforming into star schema")
    tables = transform(result.clean_df)
    for name, df in tables.items():
        logger.info("  %s: %d rows", name, len(df))

    logger.info("Loading into warehouse")
    load_to_warehouse(tables, engine)
    logger.info("ETL pipeline complete")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m etl.run_pipeline /path/to/online_retail.csv")
        sys.exit(1)
    run(sys.argv[1])
