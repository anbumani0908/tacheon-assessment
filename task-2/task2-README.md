# Task 2: Weather Data Pipeline

## What This Does

A Python pipeline that:
1. Fetches hourly weather data for Chennai from the [Open-Meteo API](https://open-meteo.com/) (free, no API key required)
2. Transforms and enriches the raw data
3. Loads it into a BigQuery table

---

## Why Open-Meteo

- No API key or account required — zero friction to run
- Returns structured, nested JSON — good for demonstrating transformation skills
- Weather data has natural derived fields (temperature categories, rain flags)
- Conceptually relevant to marketing: understanding weather patterns alongside campaign performance is a real analytical use case

---

## Project Structure

```
task-2/
├── pipeline.py        # Main pipeline script (fetch → transform → load)
├── queries.sql        # SQL summary queries for BigQuery
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

---

## How to Run

### Prerequisites

- Python 3.8+
- A Google account with BigQuery Sandbox enabled
- A GCP service account JSON key (see setup below)

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up BigQuery

1. Go to [console.cloud.google.com/bigquery](https://console.cloud.google.com/bigquery)
2. Note your **Project ID** (e.g. `regal-groove-481610-r3`)
3. Create a dataset named `weather_pipeline`
4. Go to **IAM & Admin → Service Accounts → Create Service Account**
5. Grant roles: **BigQuery Data Editor** + **BigQuery Job User**
6. Create a JSON key and download it as `gcp-key.json` in this folder

### 3. Configure the pipeline

Open `pipeline.py` and check the `CONFIG` block at the top:

```python
CONFIG = {
    "latitude": 13.0827,          # Chennai
    "longitude": 80.2707,
    "city": "Chennai",
    "timezone": "Asia/Kolkata",
    "past_days": 7,               # days of history to fetch
    "project_id": "regal-groove-481610-r3",
    "dataset_id": "weather_pipeline",
    "table_id": "hourly_weather",
    "gcp_key_path": "gcp-key.json",
}
```

Change `latitude`, `longitude`, `city`, and `timezone` to fetch data for a different location.

### 4. Run the pipeline

```bash
python pipeline.py
```

Actual output from a successful run:
```
2026-05-28 10:31:45 [INFO] === Weather Pipeline Starting ===
2026-05-28 10:31:45 [INFO] Fetching weather data for Chennai (last 7 days)...
2026-05-28 10:31:46 [INFO] Successfully fetched 336 hourly records.
2026-05-28 10:31:46 [INFO] Transforming raw data...
2026-05-28 10:31:46 [INFO] Transformation complete. 336 rows ready to load.
2026-05-28 10:31:46 [INFO] Loading 336 rows to regal-groove-481610-r3.weather_pipeline.hourly_weather...
2026-05-28 10:31:53 [INFO] Load complete. Table: regal-groove-481610-r3.weather_pipeline.hourly_weather
2026-05-28 10:31:53 [INFO] === Pipeline Finished Successfully ===
```

---

## BigQuery Schema

| Field | Type | Description |
|---|---|---|
| `timestamp` | TIMESTAMP | Hour of observation |
| `temperature_c` | FLOAT | Temperature in °C |
| `humidity_pct` | FLOAT | Relative humidity (%) |
| `precipitation_mm` | FLOAT | Rainfall in mm |
| `windspeed_kmh` | FLOAT | Wind speed in km/h |
| `weathercode` | INTEGER | WMO weather code |
| `temperature_category` | STRING | Cold / Mild / Warm / Hot (derived) |
| `weather_description` | STRING | Human-readable condition (derived) |
| `is_rainy` | BOOLEAN | True if precipitation > 0 (derived) |
| `city` | STRING | City name |
| `ingested_at` | TIMESTAMP | When this pipeline run happened |

---

## SQL Summary Query

Run this in the BigQuery console to get a daily summary:

```sql
SELECT
    DATE(timestamp)                        AS date,
    city,
    ROUND(AVG(temperature_c), 1)           AS avg_temp_c,
    ROUND(MIN(temperature_c), 1)           AS min_temp_c,
    ROUND(MAX(temperature_c), 1)           AS max_temp_c,
    ROUND(SUM(precipitation_mm), 2)        AS total_rainfall_mm,
    COUNTIF(is_rainy)                      AS rainy_hours
FROM
    `regal-groove-481610-r3.weather_pipeline.hourly_weather`
GROUP BY
    date, city
ORDER BY
    date DESC;
```

**Sample output:**

| date | city | avg_temp_c | min_temp_c | max_temp_c | total_rainfall_mm | rainy_hours |
|---|---|---|---|---|---|---|
| 2026-06-03 | Chennai | 31.4 | 2.4 | 6 |
| 2026-06-02 | Chennai | 31.3 | 1.5 | 9 |
| 2026-06-01 | Chennai | 31.4 | 0.0 | 0 |
| 2026-05-31 | Chennai | 32.2 | 3.8 | 4 |
| 2026-05-30 | Chennai | 33.2 | 0.2 | 1 |
| 2026-05-29 | Chennai | 33.8 | 0.0 | 0 |

*(Actual values will vary based on when you run the pipeline.)*

More queries are in `queries.sql`.

---

## Production Thinking

### How would you schedule this pipeline to run automatically?

Use **Google Cloud Scheduler** to trigger a **Cloud Run Job** (or Cloud Function) on a cron schedule — e.g. daily at 6am IST. The pipeline code runs in a container, the schedule fires it, and results land in BigQuery automatically. Alternatively, for a simpler setup, a cron job on any always-on server works fine.

### How would you know if it failed?

Two layers:
- **Logging to Cloud Logging** — every run writes structured logs; failures raise exceptions that get captured
- **Alerting** — set a Cloud Monitoring alert on failed job executions, which sends an email or Slack notification. For a simpler setup, wrap the pipeline in a try/except and send an email via SendGrid or similar if it throws

### What would you add or change if this needed to scale to 10x the data volume?

- Switch from `load_table_from_dataframe` to **streaming inserts** or **GCS staging** (write Parquet to Cloud Storage first, then load) — more efficient for large volumes
- Add **incremental loading** — instead of truncating and replacing the table each run, append only new records using a timestamp watermark. This avoids reprocessing data we already have.
- Add **data quality checks** before loading — e.g. row count validation, null rate checks — so bad data never silently lands in BigQuery
- Consider **Apache Beam / Dataflow** if the transformation logic grows complex

---

## What I Would Do Differently With More Time

- Add unit tests for the `transform()` function — especially the derived field logic
- Parameterise the city via CLI argument (`python pipeline.py --city Mumbai`) instead of editing the config
- Add a `--dry-run` flag that prints the transformed dataframe without loading to BigQuery — useful for local testing
- Store the GCP key path in an environment variable instead of hardcoding it in config
