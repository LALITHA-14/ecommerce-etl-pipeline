import os
import logging
from datetime import datetime

import pandas as pd

from etl_scripts.database import (
    get_connection
)

from etl_scripts.utils import (
    list_csv_files,
    standardize_columns,
    clean_text_columns,
    validate_required_columns,
    log_ingestion,
    move_to_processed
)

logger = logging.getLogger(__name__)

RAW_DIRECTORY = "data/raw_orders"
PROCESSED_DIRECTORY = "data/processed"


def ingest_raw_data():
    """
    Read all CSV files from the raw directory and load them into
    the raw_orders table using MySQL UPSERT logic.
    """

    logger.info("=" * 70)
    logger.info("Starting Ingestion Task")
    logger.info("=" * 70)

    files = list_csv_files(RAW_DIRECTORY)

    if len(files) == 0:

        logger.info("No files found.")

        return

    connection = get_connection()

    cursor = connection.cursor()

    total_records = 0

    insert_query = """
    INSERT INTO raw_orders
    (
        order_id,
        customer_id,
        product_name,
        item_price,
        quantity,
        order_date,
        load_timestamp
    )
    VALUES
    (
        %s,%s,%s,%s,%s,%s,%s
    )

    ON DUPLICATE KEY UPDATE

        customer_id=VALUES(customer_id),
        product_name=VALUES(product_name),
        item_price=VALUES(item_price),
        quantity=VALUES(quantity),
        order_date=VALUES(order_date),
        load_timestamp=VALUES(load_timestamp)
    """

    try:

        for file in files:

            logger.info(f"Reading file : {file}")

            df = pd.read_csv(file)

            df = standardize_columns(df)

            df = clean_text_columns(df)

            validate_required_columns(df)

            current_time = datetime.now()

            values = []

            for _, row in df.iterrows():

                values.append(
                    (
                        row["order_id"],
                        row["customer_id"],
                        row["product_name"],
                        row["item_price"],
                        row["quantity"],
                        row["order_date"],
                        current_time
                    )
                )

            cursor.executemany(
                insert_query,
                values
            )

            connection.commit()

            logger.info(
                f"{len(values)} records loaded from {os.path.basename(file)}"
            )

            total_records += len(values)

            move_to_processed(
                file,
                PROCESSED_DIRECTORY
            )

        log_ingestion(total_records)

        logger.info("Ingestion completed successfully.")

    except Exception as e:

        logger.exception(
            f"Ingestion failed : {e}"
        )

        connection.rollback()

        raise

    finally:

        cursor.close()

        connection.close()


def get_new_records():
    """
    Returns records that are present in raw_orders
    but not yet loaded into fact_orders.
    """

    query = """
    SELECT
        r.order_id,
        r.customer_id,
        r.product_name,
        r.item_price,
        r.quantity,
        r.order_date
    FROM raw_orders r

    LEFT JOIN fact_orders f

    ON r.order_id = f.order_id

    WHERE f.order_id IS NULL
    """

    connection = get_connection()

    try:

        dataframe = pd.read_sql(
            query,
            connection
        )

        logger.info(
            f"Retrieved {len(dataframe)} new records."
        )

        return dataframe

    finally:

        connection.close()


def get_raw_record_count():
    """
    Return total records present in raw_orders.
    """

    query = "SELECT COUNT(*) AS total FROM raw_orders"

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute(query)

    result = cursor.fetchone()

    cursor.close()

    connection.close()

    return result["total"]


def archive_processed_files():
    """
    Display processed files.
    (Optional utility function)
    """

    if not os.path.exists(PROCESSED_DIRECTORY):

        logger.info("Processed directory not found.")

        return

    files = os.listdir(PROCESSED_DIRECTORY)

    logger.info(
        f"{len(files)} processed files available."
    )

    for file in files:

        logger.info(file)