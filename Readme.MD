# Weather Data Pipeline

A production-style ETL pipeline that fetches daily weather forecasts for multiple cities, transforms and validates the data, and loads it incrementally into a SQLite database — with structured logging, a full audit trail, and automated tests.

Built as a data engineering portfolio project demonstrating core pipeline architecture patterns.

---

## What it does

- Fetches 7-day weather forecasts from the [Open-Meteo API](https://open-meteo.com/) (free, no API key required)
- Transforms raw JSON into a clean, typed schema with derived fields and human-readable weather descriptions
- Loads data incrementally — only new date/location combinations are inserted, preventing duplicates across runs
- Logs every pipeline run to an audit table with row-level stats and status
- Runs automatically on a daily schedule via Python's `schedule` library

---

## Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.13 |
| Data transformation | pandas |
| Database | SQLite (via `sqlite3`) |
| Scheduling | `schedule` library |
| Testing | pytest |
| API | Open-Meteo (REST, no auth) |

---

## Project structure

```
weather-pipeline/
├── pipeline/
│   ├── __init__.py
│   ├── extract.py       # API requests and error handling
│   ├── transform.py     # JSON → clean DataFrame
│   ├── load.py          # Incremental DB writes
│   └── audit.py         # Run history logging
├── data/
│   └── weather.db       # Auto-created on first run
├── logs/                # Daily log files (auto-created)
├── tests/
│   └── test_transform.py
├── main.py              # Orchestrator + scheduler
├── config.py            # All settings in one place
├── pytest.ini
└── requirements.txt
```

---

## Setup

**1. Clone the repo**

```bash
git clone https://github.com/YOUR_USERNAME/weather-pipeline.git
cd weather-pipeline
```

**2. Create and activate a virtual environment** (recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

---

## Running the pipeline

```bash
python main.py
```

On first run this will:
1. Create the `data/` directory and `weather.db` database
2. Fetch weather data for New York, London, and Tokyo
3. Transform and load 7 days of forecasts per city (21 rows total)
4. Log the run result to the `pipeline_runs` audit table
5. Start the scheduler — the pipeline will re-run automatically every day at 07:00

Press `Ctrl+C` to stop the scheduler.

---

## Verifying the data

Query the database directly from Python:

```bash
python -c "
import sqlite3, json
conn = sqlite3.connect('data/weather.db')

print('--- Weather Data ---')
rows = conn.execute('SELECT date, location, temp_max_c, weather_desc FROM daily_weather ORDER BY location, date').fetchall()
for r in rows:
    print(r)

print('\n--- Audit Log ---')
runs = conn.execute('SELECT run_at, status, summary FROM pipeline_runs').fetchall()
for r in runs:
    print(r[0], '|', r[1])
    print(json.loads(r[2]))
conn.close()
"
```

Or open `data/weather.db` in [DB Browser for SQLite](https://sqlitebrowser.org/) for a visual interface.

---

## Running the tests

```bash
pytest tests/ -v
```

Expected output:

```
tests/test_transform.py::test_transform_returns_dataframe PASSED
tests/test_transform.py::test_transform_row_count PASSED
tests/test_transform.py::test_temp_range_calculated PASSED
tests/test_transform.py::test_weather_desc_mapped PASSED
tests/test_transform.py::test_missing_data_raises PASSED

5 passed in 1.60s
```

---

## Database schema

**`daily_weather`** — one row per city per date

| Column | Type | Description |
|---|---|---|
| `date` | DATE | Forecast date |
| `location` | TEXT | City name |
| `temp_max_c` | REAL | Max temperature (°C) |
| `temp_min_c` | REAL | Min temperature (°C) |
| `temp_range_c` | REAL | Derived: max − min |
| `precipitation_mm` | REAL | Total precipitation (mm) |
| `windspeed_kmh` | REAL | Max wind speed (km/h) |
| `weather_code` | INTEGER | WMO weather code |
| `weather_desc` | TEXT | Human-readable description |
| `inserted_at` | TIMESTAMP | When the row was loaded |

A `UNIQUE(date, location)` constraint enforces deduplication at the database level.

**`pipeline_runs`** — audit log, one row per pipeline execution

| Column | Type | Description |
|---|---|---|
| `run_at` | TIMESTAMP | When the run started |
| `status` | TEXT | `success`, `partial`, or `failed` |
| `summary` | TEXT | JSON: new/skipped rows per city |
| `error_msg` | TEXT | Error detail if status is not success |

---

## Key engineering decisions

**Incremental loading over full refresh** — before each insert, the pipeline queries existing dates per city and filters them out. This means re-running the pipeline never duplicates data and preserves historical records even though the API only returns a 7-day window.

**Modular architecture** — extract, transform, and load are fully independent modules. Swapping SQLite for Postgres or Redshift only requires changes to `load.py`. Swapping the data source only requires changes to `extract.py`.

**Graceful partial failure** — if one city's API call fails, the others still load successfully. The run status becomes `partial` and the error is recorded in the audit log without crashing the whole pipeline.

**Structured logging** — every log line includes a timestamp, level, and module name, written to both stdout and a dated log file in `logs/`. This makes failures debuggable after the fact.

**WAL mode on SQLite** — `PRAGMA journal_mode=WAL` allows concurrent reads while the scheduler is running, avoiding database lock errors.

---

## Extending this project

- **Add more cities** — edit the `LOCATIONS` list in `config.py`
- **Add more weather fields** — add variable names to `DAILY_VARIABLES` in `config.py` and add corresponding columns to the schema in `load.py`
- **Swap SQLite for Postgres** — replace `get_connection()` in `load.py` with a `psycopg2` connection; all other code stays the same
- **Migrate to Airflow** — each of `extract.py`, `transform.py`, `load.py` maps directly onto a `PythonOperator` task inside a DAG
- **Deploy to AWS** — package as a Lambda function triggered by EventBridge on a daily schedule, writing to RDS or S3

---

## Sample output

```
2026-03-24 14:40:50 | INFO | pipeline.load  | Database initialised
2026-03-24 14:40:50 | INFO | main           | === Pipeline run started ===
2026-03-24 14:40:51 | INFO | pipeline.extract | Fetched weather for lat=40.7128, lon=-74.006
2026-03-24 14:40:51 | INFO | pipeline.transform | Transformed 7 rows for New York
2026-03-24 14:40:51 | INFO | pipeline.load  | Loaded 7 new rows for New York
2026-03-24 14:40:52 | INFO | pipeline.extract | Fetched weather for lat=51.5074, lon=-0.1278
2026-03-24 14:40:52 | INFO | pipeline.transform | Transformed 7 rows for London
2026-03-24 14:40:52 | INFO | pipeline.load  | Loaded 7 new rows for London
2026-03-24 14:40:52 | INFO | pipeline.extract | Fetched weather for lat=35.6762, lon=139.6503
2026-03-24 14:40:52 | INFO | pipeline.transform | Transformed 7 rows for Tokyo
2026-03-24 14:40:52 | INFO | pipeline.load  | Loaded 7 new rows for Tokyo
2026-03-24 14:40:52 | INFO | main           | === Pipeline finished — status: success ===
2026-03-24 14:40:52 | INFO | main           | Scheduler running — next run at 07:00 daily.
```

---


