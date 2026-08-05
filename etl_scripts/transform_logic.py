"""
transform_logic.py

Transforms raw ecommerce order data before loading into MySQL.
"""

import logging
from typing import Tuple

import pandas as pd

logger = logging.getLogger(__name__)


REQUIRED_COLUMNS = [
    "order_id",
    "customer_id",
    "product_name",
    "quantity",
    "item_price",
    "total_amount",
    "order_date",
]


def validate_columns(df: pd.DataFrame) -> None:
    """
    Validate that all required columns exist.
    """
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Basic cleaning.
    """

    df = df.copy()

    # Remove duplicate orders
    df = df.drop_duplicates(subset=["order_id"])

    # Trim whitespace
    object_columns = df.select_dtypes(include=["object"]).columns

    for column in object_columns:
        df[column] = df[column].astype(str).str.strip()

    return df


def apply_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert columns into correct datatypes.
    """

    df = df.copy()

    df["quantity"] = pd.to_numeric(
        df["quantity"],
        errors="coerce",
    )

    df["item_price"] = pd.to_numeric(
        df["item_price"],
        errors="coerce",
    )

    df["total_amount"] = pd.to_numeric(
        df["total_amount"],
        errors="coerce",
    )

    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce",
    )

    return df


def remove_invalid_records(
    df: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Separate valid and invalid records.
    """

    valid_mask = (
        df["order_id"].notna()
        & (df["order_id"] != "")
        & df["customer_id"].notna()
        & (df["customer_id"] != "")
        & df["product_name"].notna()
        & (df["product_name"] != "")
        & (df["quantity"] > 0)
        & (df["item_price"] > 0)
        & (df["total_amount"] > 0)
        & df["order_date"].notna()
    )

    valid_df = df.loc[valid_mask].copy()

    invalid_df = df.loc[~valid_mask].copy()

    return valid_df, invalid_df


def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add useful analytical columns.
    """

    df = df.copy()

    df["year"] = df["order_date"].dt.year
    df["month"] = df["order_date"].dt.month
    df["day"] = df["order_date"].dt.day

    df["load_timestamp"] = pd.Timestamp.utcnow()

    return df


def transform_data(
    raw_df: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Complete transformation pipeline.

    Returns
    -------
    valid_dataframe
    invalid_dataframe
    """

    logger.info("Starting transformation.")

    validate_columns(raw_df)

    df = clean_data(raw_df)

    df = apply_data_types(df)

    valid_df, invalid_df = remove_invalid_records(df)

    valid_df = add_derived_columns(valid_df)

    logger.info(
        "Transformation complete. Valid rows=%s Invalid rows=%s",
        len(valid_df),
        len(invalid_df),
    )

    return valid_df, invalid_df