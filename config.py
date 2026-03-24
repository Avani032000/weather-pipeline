# config.py
import os

# Open-Meteo API — free, no key needed
API_BASE_URL = "https://api.open-meteo.com/v1/forecast"

# Locations to track
LOCATIONS = [
    {"name": "New York",  "latitude": 40.7128, "longitude": -74.0060},
    {"name": "London",    "latitude": 51.5074, "longitude": -0.1278},
    {"name": "Tokyo",     "latitude": 35.6762, "longitude": 139.6503},
]

# Fields to request from the API
DAILY_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "windspeed_10m_max",
    "weathercode",
]

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "weather.db")
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")