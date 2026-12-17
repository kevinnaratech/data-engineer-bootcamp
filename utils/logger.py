import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="etl_pipeline.log"
)

logging.info("ETL Pipeline started")
logging.info("Extract process started")
logging.warning("Some records contain null values")
logging.error("Failed to load data")