import logging
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)


def is_valid_order_id(order_id):
    """
    Validate order_id.
    """

    if pd.isna(order_id):
        return False

    if str(order_id).strip() == "":
        return False

    return True


def is_valid_price(price):
    """
    Price must be greater than zero.
    """

    try:
        return float(price) > 0
    except Exception:
        return False


def is_valid_quantity(quantity):
    """
    Quantity must be a positive integer.
    """

    try:
        return int(quantity) > 0
    except Exception:
        return False


def is_valid_date(order_date):
    """
    Validate datetime format.
    """

    try:
        pd.to_datetime(order_date)
        return True
    except Exception:
        return False


def validate_record(record):
    """
    Validate a single record.

    Returns:
        (True, "")
        (False, error_message)
    """

    if not is_valid_order_id(record.get("order_id")):
        return False, "Invalid or missing order_id"

    if not is_valid_price(record.get("item_price")):
        return False, "Invalid item_price"

    if not is_valid_quantity(record.get("quantity")):
        return False, "Invalid quantity"

    if not is_valid_date(record.get("order_date")):
        return False, "Invalid order_date"

    return True, ""


def validate_dataframe(df):
    """
    Split dataframe into valid and invalid records.

    Returns:
        valid_df
        invalid_df
    """

    valid_rows = []
    invalid_rows = []

    seen_order_ids = set()

    for _, row in df.iterrows():

        record = row.to_dict()

        is_valid, message = validate_record(record)

        if is_valid:

            order_id = record["order_id"]

            if order_id in seen_order_ids:

                record["error_message"] = "Duplicate order_id within batch"
                invalid_rows.append(record)

            else:

                seen_order_ids.add(order_id)
                valid_rows.append(record)

        else:

            record["error_message"] = message
            invalid_rows.append(record)

    valid_df = pd.DataFrame(valid_rows)

    invalid_df = pd.DataFrame(invalid_rows)

    logger.info(
        "Validation Complete | Valid=%s | Invalid=%s",
        len(valid_df),
        len(invalid_df)
    )

    return valid_df, invalid_df


def prepare_error_records(invalid_df):
    """
    Prepare invalid dataframe for insertion into
    error_records table.
    """

    if invalid_df.empty:
        return []

    error_records = []

    for _, row in invalid_df.iterrows():

        source_data = row.drop(
            labels=["error_message"],
            errors="ignore"
        ).to_dict()

        error_records.append(

            (
                str(source_data),
                row.get("error_message"),
                datetime.now()
            )

        )

    return error_records


def count_validation_errors(invalid_df):
    """
    Count validation errors by type.
    """

    if invalid_df.empty:
        return {}

    return (
        invalid_df["error_message"]
        .value_counts()
        .to_dict()
    )


def log_validation_summary(valid_df, invalid_df):
    """
    Log validation statistics.
    """

    logger.info("=" * 60)
    logger.info("Validation Summary")
    logger.info("=" * 60)

    logger.info("Valid Records   : %s", len(valid_df))
    logger.info("Invalid Records : %s", len(invalid_df))

    if not invalid_df.empty:

        logger.info("Error Breakdown:")

        for error, count in count_validation_errors(invalid_df).items():

            logger.info("%s -> %s", error, count)

    logger.info("=" * 60)