import logging
import schedule
import time
import os
from datetime import datetime

from config import LOCATIONS, LOG_DIR
from pipeline.extract import fetch_weather
from pipeline.transform import transform_weather
from pipeline.load import initialise_db, load_incremental
from pipeline.audit import init_audit_table, log_run

# ── Logging setup ──────────────────────────────────────────────
os.makedirs(LOG_DIR, exist_ok=True)
log_file = os.path.join(LOG_DIR, f"pipeline_{datetime.now().strftime('%Y%m%d')}.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("main")

# ── Pipeline run ───────────────────────────────────────────────
def run_pipeline():
    logger.info("=== Pipeline run started ===")
    summaries = []
    errors = []

    for loc in LOCATIONS:
        try:
            raw = fetch_weather(loc["latitude"], loc["longitude"])
            df  = transform_weather(raw, loc["name"])
            summary = load_incremental(df)
            summaries.append(summary)
        except Exception as e:
            logger.error(f"Failed for {loc['name']}: {e}")
            errors.append({"location": loc["name"], "error": str(e)})

    status = "failed" if len(errors) == len(LOCATIONS) else \
             "partial" if errors else "success"

    log_run(status=status, summary=summaries, error=str(errors) if errors else None)
    logger.info(f"=== Pipeline finished — status: {status} ===")

# ── Entry point ────────────────────────────────────────────────
if __name__ == "__main__":
    initialise_db()
    init_audit_table()

    # Run once immediately on startup
    run_pipeline()

    # Then schedule daily at 07:00
    schedule.every().day.at("07:00").do(run_pipeline)
    logger.info("Scheduler running — next run at 07:00 daily. Ctrl+C to stop.")

    while True:
        schedule.run_pending()
        time.sleep(60)