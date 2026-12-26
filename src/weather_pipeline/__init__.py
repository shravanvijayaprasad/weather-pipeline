import requests
from weather_pipeline.storage import save_reading
API_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_current_weather(latitude: float, longitude: float) -> dict:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,wind_speed_10m",
        "timezone": "America/New_York",
    }
    response = requests.get(API_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def main() -> None:
    weather = fetch_current_weather(40.71, -74.01)
    current = weather["current"]
    print(f"New York at {current['time']}: {current['temperature_2m']}°C")
    print(f"New York wind speed at {current['time']}: {current['wind_speed_10m']} km/h")
    save_reading("New York", current)
    