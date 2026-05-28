"""
Weather Data Pipeline
Fetches hourly weather data from Open-Meteo API,
transforms it, and loads it into BigQuery.
"""

import os
import logging
import requests
import pandas as pd
from datetime import datetime, timedelta
from google.cloud import bigquery

# ── Logging setup ────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Parameters (change these without touching logic) ─────────────────────────
CONFIG = {
    "latitude": 13.0827,          # Chennai
    "longitude": 80.2707,
    "city": "Chennai",
    "timezone": "Asia/Kolkata",
    "past_days": 7,               # how many days of history to fetch
    "project_id": "regal-groove-481610-r3",
    "dataset_id": "weather_pipeline",
    "table_id": "hourly_weather",
    "gcp_key_path": "gcp-key.json",  # path to your service account JSON key
}

API_URL = "https://api.open-meteo.com/v1/forecast"


# ── Step 1: Fetch ─────────────────────────────────────────────────────────────
def fetch_weather(config: dict) -> dict:
    """Call Open-Meteo API and return raw JSON response."""
    params = {
        "latitude": config["latitude"],
        "longitude": config["longitude"],
        "timezone": config["timezone"],
        "past_days": config["past_days"],
        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "windspeed_10m",
            "weathercode",
        ],
    }

    log.info(f"Fetching weather data for {config['city']} (last {config['past_days']} days)...")

    try:
        response = requests.get(API_URL, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        log.info(f"Successfully fetched {len(data['hourly']['time'])} hourly records.")
        return data
    except requests.exceptions.Timeout:
        log.error("API request timed out.")
        raise
    except requests.exceptions.HTTPError as e:
        log.error(f"HTTP error from API: {e}")
        raise
    except requests.exceptions.RequestException as e:
        log.error(f"Failed to reach Open-Meteo API: {e}")
        raise
    except KeyError:
        log.error("Unexpected API response structure — missing 'hourly' key.")
        raise


# ── Step 2: Transform ─────────────────────────────────────────────────────────
def transform(raw: dict, city: str) -> pd.DataFrame:
    """Flatten nested JSON, clean nulls, and add derived fields."""
    log.info("Transforming raw data...")

    hourly = raw.get("hourly", {})

    # Flatten into a dataframe
    df = pd.DataFrame({
        "timestamp":        hourly.get("time", []),
        "temperature_c":    hourly.get("temperature_2m", []),
        "humidity_pct":     hourly.get("relative_humidity_2m", []),
        "precipitation_mm": hourly.get("precipitation", []),
        "windspeed_kmh":    hourly.get("windspeed_10m", []),
        "weathercode":      hourly.get("weathercode", []),
    })

    # Parse timestamp
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    # Handle nulls — fill numeric columns with None (BigQuery-safe)
    numeric_cols = ["temperature_c", "humidity_pct", "precipitation_mm", "windspeed_kmh", "weathercode"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop rows where timestamp couldn't be parsed
    before = len(df)
    df = df.dropna(subset=["timestamp"])
    dropped = before - len(df)
    if dropped:
        log.warning(f"Dropped {dropped} rows with unparseable timestamps.")

    # ── Derived fields ────────────────────────────────────────────────────────

    # 1. Temperature category (useful for grouping/filtering)
    def categorise_temp(t):
        if pd.isna(t):
            return None
        elif t < 15:
            return "Cold"
        elif t < 25:
            return "Mild"
        elif t < 35:
            return "Warm"
        else:
            return "Hot"

    df["temperature_category"] = df["temperature_c"].apply(categorise_temp)

    # 2. Human-readable weather description from WMO weather code
    WMO_CODES = {
        0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Fog", 48: "Depositing rime fog",
        51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
        61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
        71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
        80: "Slight showers", 81: "Moderate showers", 82: "Violent showers",
        95: "Thunderstorm", 96: "Thunderstorm with hail",
    }
    df["weather_description"] = df["weathercode"].map(WMO_CODES).fillna("Unknown")

    # 3. Is it a rainy hour? (boolean flag useful for filtering)
    df["is_rainy"] = df["precipitation_mm"] > 0

    # 4. Add city name and ingestion timestamp
    df["city"] = city
    df["ingested_at"] = datetime.utcnow()

    log.info(f"Transformation complete. {len(df)} rows ready to load.")
    return df


# ── Step 3: Load to BigQuery ──────────────────────────────────────────────────
def load_to_bigquery(df: pd.DataFrame, config: dict) -> None:
    """Write dataframe to BigQuery, replacing the table each run."""
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = config["gcp_key_path"]

    client = bigquery.Client(project=config["project_id"])
    table_ref = f"{config['project_id']}.{config['dataset_id']}.{config['table_id']}"

    schema = [
        bigquery.SchemaField("timestamp",            "TIMESTAMP"),
        bigquery.SchemaField("temperature_c",        "FLOAT"),
        bigquery.SchemaField("humidity_pct",         "FLOAT"),
        bigquery.SchemaField("precipitation_mm",     "FLOAT"),
        bigquery.SchemaField("windspeed_kmh",        "FLOAT"),
        bigquery.SchemaField("weathercode",          "INTEGER"),
        bigquery.SchemaField("temperature_category", "STRING"),
        bigquery.SchemaField("weather_description",  "STRING"),
        bigquery.SchemaField("is_rainy",             "BOOLEAN"),
        bigquery.SchemaField("city",                 "STRING"),
        bigquery.SchemaField("ingested_at",          "TIMESTAMP"),
    ]

    job_config = bigquery.LoadJobConfig(
        schema=schema,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,  # replace on each run
    )

    log.info(f"Loading {len(df)} rows to {table_ref}...")

    try:
        job = client.load_table_from_dataframe(df, table_ref, job_config=job_config)
        job.result()  # wait for job to complete
        log.info(f"Load complete. Table: {table_ref}")
    except Exception as e:
        log.error(f"BigQuery load failed: {e}")
        raise


# ── Main ──────────────────────────────────────────────────────────────────────
def run():
    log.info("=== Weather Pipeline Starting ===")
    raw = fetch_weather(CONFIG)
    df = transform(raw, CONFIG["city"])
    load_to_bigquery(df, CONFIG)
    log.info("=== Pipeline Finished Successfully ===")


if __name__ == "__main__":
    run()
