import os
import json
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd

# ------------------------------------------------------------------
# Logging Configuration
# ------------------------------------------------------------------

LOG_FORMAT = "%(asctime)s | %(levelname)s | %(message)s"

logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT
)

logger = logging.getLogger(__name__)

# ------------------------------------------------------------------
# Directory Utilities
# ------------------------------------------------------------------


def ensure_directory(directory_path):
    """
    Create directory if it does not exist.
    """

    Path(directory_path).mkdir(
        parents=True,
        exist_ok=True
    )


def list_csv_files(directory):
    """
    Return all CSV files from a directory.
    """

    ensure_directory(directory)

    csv_files = sorted(
        [
            os.path.join(directory, file)
            for file in os.listdir(directory)
            if file.endswith(".csv")
        ]
    )

    logger.info(f"Found {len(csv_files)} CSV files.")

    return csv_files


# ------------------------------------------------------------------
# File Utilities
# ------------------------------------------------------------------


def read_csv(file_path):
    """
    Read CSV file into DataFrame.
    """

    logger.info(f"Reading {file_path}")

    return pd.read_csv(file_path)


def save_csv(df, output_path):
    """
    Save DataFrame to CSV.
    """

    ensure_directory(os.path.dirname(output_path))

    df.to_csv(
        output_path,
        index=False
    )

    logger.info(f"Saved file -> {output_path}")


# ------------------------------------------------------------------
# Date Utilities
# ------------------------------------------------------------------


def current_timestamp():
    """
    Current datetime.
    """

    return datetime.now()


def timestamp_string():
    """
    Timestamp string.
    """

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ------------------------------------------------------------------
# JSON Utilities
# ------------------------------------------------------------------


def dataframe_to_json(df):
    """
    Convert dataframe to JSON.
    """

    return json.loads(
        df.to_json(
            orient="records"
        )
    )


def row_to_json(row):
    """
    Convert pandas row into JSON string.
    """

    if hasattr(row, "to_dict"):
        row = row.to_dict()

    return json.dumps(
        row,
        default=str
    )


# ------------------------------------------------------------------
# Logging Helpers
# ------------------------------------------------------------------


def log_ingestion(total_rows):
    logger.info("=" * 60)
    logger.info(f"Ingested Records      : {total_rows}")
    logger.info("=" * 60)


def log_validation(valid_rows, invalid_rows):

    logger.info("=" * 60)
    logger.info(f"Valid Records         : {valid_rows}")
    logger.info(f"Invalid Records       : {invalid_rows}")
    logger.info("=" * 60)


def log_loading(inserted_rows):

    logger.info("=" * 60)
    logger.info(f"Loaded into Warehouse : {inserted_rows}")
    logger.info("=" * 60)


# ------------------------------------------------------------------
# Duplicate Helpers
# ------------------------------------------------------------------


def remove_duplicate_orders(df):
    """
    Remove duplicate order IDs.
    """

    before = len(df)

    df = df.drop_duplicates(
        subset=["order_id"]
    )

    after = len(df)

    logger.info(
        f"Removed {before-after} duplicate rows."
    )

    return df


# ------------------------------------------------------------------
# Data Cleaning
# ------------------------------------------------------------------


def standardize_columns(df):
    """
    Standardize DataFrame column names.
    """

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    return df


def clean_text_columns(df):

    object_columns = df.select_dtypes(
        include="object"
    ).columns

    for column in object_columns:

        df[column] = (
            df[column]
            .astype(str)
            .str.strip()
        )

    return df


# ------------------------------------------------------------------
# Processed Files
# ------------------------------------------------------------------


def move_to_processed(file_path, processed_directory):
    """
    Move processed file after successful ingestion.
    """

    ensure_directory(processed_directory)

    destination = os.path.join(
        processed_directory,
        os.path.basename(file_path)
    )

    os.rename(file_path, destination)

    logger.info(
        f"Moved {file_path} -> {destination}"
    )


# ------------------------------------------------------------------
# Statistics
# ------------------------------------------------------------------


def dataframe_summary(df):

    logger.info("-" * 60)

    logger.info(f"Rows    : {len(df)}")

    logger.info(f"Columns : {len(df.columns)}")

    logger.info(df.dtypes)

    logger.info("-" * 60)


# ------------------------------------------------------------------
# Validation Helpers
# ------------------------------------------------------------------


def file_exists(file_path):

    return os.path.exists(file_path)


def is_dataframe_empty(df):

    return df.empty


def validate_required_columns(df):

    required_columns = [

        "order_id",

        "customer_id",

        "product_name",

        "item_price",

        "quantity",

        "order_date"

    ]

    missing = []

    for column in required_columns:

        if column not in df.columns:

            missing.append(column)

    if missing:

        raise ValueError(
            f"Missing Columns : {missing}"
        )

    return True