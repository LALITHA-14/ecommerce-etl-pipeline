import os
import logging
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


def get_connection():
    """
    Create and return a MySQL database connection.
    """

    try:
        connection = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "mysql"),
            port=int(os.getenv("MYSQL_PORT", 3306)),
            user=os.getenv("MYSQL_USER"),
            password=os.getenv("MYSQL_PASSWORD"),
            database=os.getenv("MYSQL_DATABASE")
        )

        if connection.is_connected():
            logger.info("Connected to MySQL database.")
            return connection

    except Error as e:
        logger.error(f"Database connection failed: {e}")
        raise


def execute_query(query, values=None):
    """
    Execute INSERT, UPDATE or DELETE queries.
    """

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        if values:
            cursor.execute(query, values)
        else:
            cursor.execute(query)

        connection.commit()

        logger.info("Query executed successfully.")

    except Error as e:
        logger.error(f"Query execution failed: {e}")
        raise

    finally:

        if connection and connection.is_connected():
            cursor.close()
            connection.close()


def execute_many(query, values):
    """
    Execute multiple INSERT operations.
    """

    connection = None

    try:

        connection = get_connection()

        cursor = connection.cursor()

        cursor.executemany(query, values)

        connection.commit()

        logger.info(f"{cursor.rowcount} rows inserted.")

    except Error as e:

        logger.error(f"Bulk insert failed: {e}")
        raise

    finally:

        if connection and connection.is_connected():
            cursor.close()
            connection.close()


def fetch_all(query, values=None):
    """
    Execute SELECT query and return all rows.
    """

    connection = None

    try:

        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        if values:
            cursor.execute(query, values)
        else:
            cursor.execute(query)

        records = cursor.fetchall()

        return records

    except Error as e:

        logger.error(f"Fetch failed: {e}")
        raise

    finally:

        if connection and connection.is_connected():
            cursor.close()
            connection.close()


def fetch_one(query, values=None):
    """
    Execute SELECT query and return one row.
    """

    connection = None

    try:

        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        if values:
            cursor.execute(query, values)
        else:
            cursor.execute(query)

        record = cursor.fetchone()

        return record

    except Error as e:

        logger.error(f"Fetch failed: {e}")
        raise

    finally:

        if connection and connection.is_connected():
            cursor.close()
            connection.close()


def table_exists(table_name):
    """
    Check whether a table exists.
    """

    query = """
    SELECT COUNT(*)
    FROM information_schema.tables
    WHERE table_schema=%s
    AND table_name=%s
    """

    result = fetch_one(
        query,
        (
            os.getenv("MYSQL_DATABASE"),
            table_name
        )
    )

    return list(result.values())[0] > 0


def close_connection(connection):
    """
    Safely close a database connection.
    """

    if connection:

        if connection.is_connected():

            connection.close()

            logger.info("Database connection closed.")