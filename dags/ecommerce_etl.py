"""
ecommerce_etl.py

Apache Airflow DAG for Ecommerce ETL Pipeline.
"""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

# --------------------------------------------------------------------
# Make project root importable inside Airflow
# --------------------------------------------------------------------
PROJECT_ROOT = "/opt/airflow"

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from etl_scripts.ingest import ingest_raw_data
from etl_scripts.transform_logic import transform_data
from etl_scripts.loader import load_pipeline

logger = logging.getLogger(__name__)

RAW_DATA_DIR = "/opt/airflow/data/raw_orders"

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "mysql"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "ecommerce_user"),
    "password": os.getenv("MYSQL_PASSWORD", "ecommerce_password"),
    "database": os.getenv("MYSQL_DATABASE", "ecommerce_db"),
}


def ingest_task(**context):
    """
    Read all raw CSV files.
    """

    logger.info("Starting ingestion")

    dataframe = ingest_raw_data(RAW_DATA_DIR)

    context["ti"].xcom_push(
        key="raw_dataframe",
        value=dataframe.to_json(date_format="iso"),
    )


def transform_task(**context):
    """
    Transform dataframe.
    """

    ti = context["ti"]

    raw_json = ti.xcom_pull(
        task_ids="ingest_orders",
        key="raw_dataframe",
    )

    import pandas as pd

    raw_df = pd.read_json(raw_json)

    valid_df, invalid_df = transform_data(raw_df)

    ti.xcom_push(
        key="valid_dataframe",
        value=valid_df.to_json(date_format="iso"),
    )

    ti.xcom_push(
        key="invalid_dataframe",
        value=invalid_df.to_json(date_format="iso"),
    )

    logger.info(
        "Transformation complete. Valid=%s Invalid=%s",
        len(valid_df),
        len(invalid_df),
    )


def load_task(**context):
    """
    Load transformed data into MySQL.
    """

    ti = context["ti"]

    import pandas as pd

    valid_df = pd.read_json(
        ti.xcom_pull(
            task_ids="transform_orders",
            key="valid_dataframe",
        )
    )

    invalid_df = pd.read_json(
        ti.xcom_pull(
            task_ids="transform_orders",
            key="invalid_dataframe",
        )
    )

    inserted = load_pipeline(
        valid_df,
        invalid_df,
        MYSQL_CONFIG,
    )

    logger.info(
        "Loaded %s rows into MySQL",
        inserted,
    )


default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="ecommerce_etl",
    description="Ecommerce ETL Pipeline",
    default_args=default_args,
    schedule="@daily",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["etl", "mysql", "ecommerce"],
) as dag:

    ingest_orders = PythonOperator(
        task_id="ingest_orders",
        python_callable=ingest_task,
    )

    transform_orders = PythonOperator(
        task_id="transform_orders",
        python_callable=transform_task,
    )

    load_orders = PythonOperator(
        task_id="load_orders",
        python_callable=load_task,
    )

    ingest_orders >> transform_orders >> load_orders