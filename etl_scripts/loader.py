"""
loader.py

Loads transformed ecommerce order data into MySQL using
idempotent UPSERT logic.
"""

import logging
from typing import Optional

import mysql.connector
import pandas as pd
from mysql.connector import Error

logger = logging.getLogger(__name__)


def get_mysql_connection(config: dict):
    """
    Create MySQL connection.

    Parameters
    ----------
    config : dict
        {
            host,
            port,
            user,
            password,
            database
        }
    """

    return mysql.connector.connect(
        host=config["host"],
        port=config.get("port", 3306),
        user=config["user"],
        password=config["password"],
        database=config["database"],
        autocommit=False,
    )


def create_cursor(connection):
    """Return buffered cursor."""
    return connection.cursor(buffered=True)


UPSERT_QUERY = """
INSERT INTO ecommerce_orders
(
    order_id,
    customer_id,
    product_name,
    quantity,
    item_price,
    total_amount,
    order_date,
    year,
    month,
    day,
    load_timestamp
)
VALUES
(
    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
)
ON DUPLICATE KEY UPDATE
    customer_id=VALUES(customer_id),
    product_name=VALUES(product_name),
    quantity=VALUES(quantity),
    item_price=VALUES(item_price),
    total_amount=VALUES(total_amount),
    order_date=VALUES(order_date),
    year=VALUES(year),
    month=VALUES(month),
    day=VALUES(day),
    load_timestamp=VALUES(load_timestamp);
"""


def dataframe_to_records(df: pd.DataFrame):
    """
    Convert dataframe into tuple records.
    """

    records = []

    for _, row in df.iterrows():

        records.append(
            (
                row["order_id"],
                row["customer_id"],
                row["product_name"],
                int(row["quantity"]),
                float(row["item_price"]),
                float(row["total_amount"]),
                row["order_date"].date(),
                int(row["year"]),
                int(row["month"]),
                int(row["day"]),
                row["load_timestamp"].to_pydatetime(),
            )
        )

    return records


def load_dataframe(
    df: pd.DataFrame,
    mysql_config: dict,
) -> int:
    """
    Load dataframe into MySQL.

    Returns
    -------
    Number of processed rows.
    """

    if df.empty:
        logger.info("No rows available for loading.")
        return 0

    connection = None
    cursor = None

    try:

        connection = get_mysql_connection(mysql_config)

        cursor = create_cursor(connection)

        records = dataframe_to_records(df)

        cursor.executemany(
            UPSERT_QUERY,
            records,
        )

        connection.commit()

        logger.info(
            "Successfully loaded %s rows.",
            cursor.rowcount,
        )

        return len(records)

    except Error as exc:

        logger.exception(
            "Database loading failed: %s",
            exc,
        )

        if connection:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


def load_invalid_records(
    invalid_df: pd.DataFrame,
    output_file: Optional[str] = "data/invalid_records.csv",
):
    """
    Save rejected records for auditing.
    """

    if invalid_df.empty:
        logger.info("No invalid records found.")
        return

    invalid_df.to_csv(
        output_file,
        index=False,
    )

    logger.info(
        "Saved %s invalid rows to %s",
        len(invalid_df),
        output_file,
    )


def load_pipeline(
    valid_df: pd.DataFrame,
    invalid_df: pd.DataFrame,
    mysql_config: dict,
):
    """
    Execute complete loading stage.
    """

    logger.info("Starting loading phase.")

    inserted = load_dataframe(
        valid_df,
        mysql_config,
    )

    load_invalid_records(invalid_df)

    logger.info(
        "Loading complete. %s records processed.",
        inserted,
    )

    return inserted


if __name__ == "__main__":

    print(
        "loader.py provides reusable loading functions "
        "for the Airflow ETL pipeline."
    )