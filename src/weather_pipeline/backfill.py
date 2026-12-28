import requests

from weather_pipeline import API_URL, CITIES, City
from weather_pipeline.storage import save_reading


def fetch_history(city: City) -> list[dict]:
    """Return hourly readings for the past 7 days, with times in UTC."""
    params = {
        "latitude": city.latitude,
        "longitude": city.longitude,
        "hourly": "temperature_2m,wind_speed_10m",
        "past_days": 7,
        "forecast_days": 0,
        "timezone": "GMT",
    }
    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()
    hourly = response.json()["hourly"]

    readings = []
    for time, temperature, wind in zip(
        hourly["time"], hourly["temperature_2m"], hourly["wind_speed_10m"], strict=True
    ):
        readings.append(
            {
                "time": time,
                "temperature_2m": temperature,
                "wind_speed_10m": wind,
            }
        )
    return readings


def main() -> None:
    for city in CITIES:
        readings = fetch_history(city)
        for reading in readings:
            save_reading(city.name, reading)
        print(f"{city.name}: processed {len(readings)} readings")
