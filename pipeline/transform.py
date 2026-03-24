import pandas as pd
import logging

logger = logging.getLogger(__name__)

# Map WMO weather codes to human-readable descriptions
WMO_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Foggy", 51: "Light drizzle", 61: "Slight rain", 63: "Moderate rain",
    71: "Slight snow", 80: "Rain showers", 95: "Thunderstorm",
}

def transform_weather(raw: dict, location_name: str) -> pd.DataFrame:
    """
    Flatten the nested API response into a tidy dataframe.
    Each row = one location + one date.
    """
    daily = raw.get("daily", {})
    if not daily or "time" not in daily:
        raise ValueError(f"Unexpected API response structure for {location_name}")

    df = pd.DataFrame(daily)

    # Rename columns to clean snake_case names
    df = df.rename(columns={
        "time":                  "date",
        "temperature_2m_max":    "temp_max_c",
        "temperature_2m_min":    "temp_min_c",
        "precipitation_sum":     "precipitation_mm",
        "windspeed_10m_max":     "windspeed_kmh",
        "weathercode":           "weather_code",
    })

    # Add derived columns
    df["location"]        = location_name
    df["temp_range_c"]    = df["temp_max_c"] - df["temp_min_c"]
    df["weather_desc"]    = df["weather_code"].map(WMO_CODES).fillna("Unknown")
    df["date"]            = pd.to_datetime(df["date"]).dt.date

    # Column order
    cols = [
        "date", "location", "temp_max_c", "temp_min_c",
        "temp_range_c", "precipitation_mm", "windspeed_kmh",
        "weather_code", "weather_desc",
    ]
    df = df[cols]

    logger.info(f"Transformed {len(df)} rows for {location_name}")
    return df