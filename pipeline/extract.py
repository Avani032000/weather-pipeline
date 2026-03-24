import requests
import logging
from config import API_BASE_URL, DAILY_VARIABLES

logger = logging.getLogger(__name__)

def fetch_weather(latitude: float, longitude: float, days: int = 7) -> dict:
    """
    Fetch daily weather forecast for a lat/lon.
    Returns the raw API response dict, or raises on failure.
    """
    params = {
        "latitude":        latitude,
        "longitude":       longitude,
        "daily":           ",".join(DAILY_VARIABLES),
        "forecast_days":   days,
        "timezone":        "auto",
    }

    try:
        response = requests.get(API_BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        logger.info(f"Fetched weather for lat={latitude}, lon={longitude}")
        return response.json()

    except requests.exceptions.Timeout:
        logger.error("API request timed out")
        raise
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error: {e.response.status_code}")
        raise