import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import requests

from weather_pipeline.storage import save_reading, show_readings

API_URL = "https://api.open-meteo.com/v1/forecast"


@dataclass(frozen=True)
class City:
    name: str
    latitude: float
    longitude: float
    timezone: str


CITIES = [
    City("New York", 40.71, -74.01, "America/New_York"),
    City("London", 51.51, -0.13, "Europe/London"),
    City("Tokyo", 35.68, 139.69, "Asia/Tokyo"),
]


def fetch_current_weather(latitude: float, longitude: float) -> dict:
    """Return the current reading, with its time in UTC."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,wind_speed_10m",
        "timezone": "GMT",
    }
    response = requests.get(API_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()["current"]


def print_reading(city: City, current: dict) -> None:
    observed_at = datetime.fromisoformat(current["time"]).replace(tzinfo=UTC)
    local_time = observed_at.astimezone(ZoneInfo(city.timezone))
    print(
        f"{city.name} at {local_time:%Y-%m-%d %H:%M} local time: "
        f"{current['temperature_2m']}°C, wind {current['wind_speed_10m']} km/h"
    )


def main() -> None:
    failed = []
    for city in CITIES:
        try:
            current = fetch_current_weather(city.latitude, city.longitude)
        # KeyError: the API answered, but without a current reading.
        except (requests.RequestException, KeyError) as error:
            print(f"{city.name} failed: {error!r}", file=sys.stderr)
            failed.append(city.name)
            continue
        save_reading(city.name, current)
        print_reading(city, current)

    show_readings()
    if failed:
        sys.exit(f"Could not fetch weather for: {', '.join(failed)}")
