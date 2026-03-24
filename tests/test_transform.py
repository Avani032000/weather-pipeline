import pytest
import pandas as pd
from pipeline.transform import transform_weather

SAMPLE_RAW = {
    "daily": {
        "time":               ["2024-01-01", "2024-01-02"],
        "temperature_2m_max": [10.5, 12.0],
        "temperature_2m_min": [3.2,  5.0],
        "precipitation_sum":  [0.0,  2.5],
        "windspeed_10m_max":  [15.0, 20.0],
        "weathercode":        [0,    61],
    }
}

def test_transform_returns_dataframe():
    df = transform_weather(SAMPLE_RAW, "Test City")
    assert isinstance(df, pd.DataFrame)

def test_transform_row_count():
    df = transform_weather(SAMPLE_RAW, "Test City")
    assert len(df) == 2

def test_temp_range_calculated():
    df = transform_weather(SAMPLE_RAW, "Test City")
    assert df["temp_range_c"].iloc[0] == pytest.approx(10.5 - 3.2, rel=1e-3)

def test_weather_desc_mapped():
    df = transform_weather(SAMPLE_RAW, "Test City")
    assert df["weather_desc"].iloc[0] == "Clear sky"
    assert df["weather_desc"].iloc[1] == "Slight rain"

def test_missing_data_raises():
    with pytest.raises(ValueError):
        transform_weather({}, "Bad City")