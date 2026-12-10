"""PostgreSQL connection helpers for the Knowledge Base project."""

import os
import sys
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from psycopg2.extensions import connection


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def connect_db() -> connection:
    """Connect to PostgreSQL using settings from the project-root .env file."""
    load_dotenv(PROJECT_ROOT / ".env")

    required_settings = ("DB_NAME", "DB_USER", "DB_PASSWORD")
    missing_settings = [
        setting for setting in required_settings if not os.getenv(setting)
    ]
    if missing_settings:
        missing = ", ".join(missing_settings)
        raise ValueError(f"Missing required database setting(s): {missing}")

    try:
        port = int(os.getenv("DB_PORT", "5432"))
    except ValueError as exc:
        raise ValueError("DB_PORT must be an integer.") from exc

    try:
        return psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=port,
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            connect_timeout=5,
        )
    except psycopg2.Error as exc:
        raise ConnectionError(
            "Could not connect to PostgreSQL. Check that the server is running "
            "and the .env connection settings are correct."
        ) from exc


def test_connection() -> None:
    """Run a small query and always close the connection afterward."""
    database = connect_db()
    try:
        with database.cursor() as cursor:
            cursor.execute("SELECT 1;")
            result = cursor.fetchone()
        if result != (1,):
            raise RuntimeError(
                "The PostgreSQL connection test returned an unexpected result."
            )
    finally:
        database.close()


def main() -> int:
    try:
        test_connection()
    except (ConnectionError, ValueError, RuntimeError) as exc:
        print(f"Database connection test failed: {exc}", file=sys.stderr)
        return 1

    print("PostgreSQL connection successful.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
