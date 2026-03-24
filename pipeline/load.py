import os
import sqlite3
import pandas as pd
import logging
from config import DB_PATH

logger = logging.getLogger(__name__)

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS daily_weather (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    date              DATE        NOT NULL,
    location          TEXT        NOT NULL,
    temp_max_c        REAL,
    temp_min_c        REAL,
    temp_range_c      REAL,
    precipitation_mm  REAL,
    windspeed_kmh     REAL,
    weather_code      INTEGER,
    weather_desc      TEXT,
    inserted_at       TIMESTAMP   DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (date, location)       -- prevents duplicate rows
);
"""

def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")  # better concurrent reads
    return conn

def initialise_db():
    """Create table if it doesn't exist yet."""
    with get_connection() as conn:
        conn.execute(CREATE_TABLE_SQL)
    logger.info("Database initialised")

def get_existing_dates(location: str) -> set:
    """Return dates we already have for a location — used for incremental check."""
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT date FROM daily_weather WHERE location = ?", (location,)
        )
        return {row[0] for row in cursor.fetchall()}

def load_incremental(df: pd.DataFrame) -> dict:
    """
    Insert only new rows (date+location combos not already in DB).
    Returns a summary dict for the audit log.
    """
    location = df["location"].iloc[0]
    existing = get_existing_dates(location)

    # Filter to only new dates
    new_df = df[~df["date"].astype(str).isin(existing)]

    if new_df.empty:
        logger.info(f"No new rows for {location} — all dates already loaded")
        return {"location": location, "new_rows": 0, "skipped_rows": len(df)}

    with get_connection() as conn:
        new_df.to_sql(
            "daily_weather",
            conn,
            if_exists="append",
            index=False,
            method="multi",
        )

    summary = {
        "location":    location,
        "new_rows":    len(new_df),
        "skipped_rows": len(df) - len(new_df),
    }
    logger.info(f"Loaded {summary['new_rows']} new rows for {location}")
    return summary