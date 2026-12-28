import duckdb
import pytest
import requests

import weather_pipeline
from weather_pipeline import storage

OBSERVED_AT = "2026-07-01T20:00"


class FakeApi:
    """Stands in for requests.get so no test reaches the real API."""

    def __init__(self):
        self.failing_latitudes = {}
        self.requested_timezones = []

    def get(self, url, params, timeout):
        self.requested_timezones.append(params["timezone"])
        response = requests.Response()
        response.status_code = 200
        response._content = (
            f'{{"current": {{"time": "{OBSERVED_AT}", '
            '"temperature_2m": 20.5, "wind_speed_10m": 10.0}}'
        ).encode()
        failure = self.failing_latitudes.get(params["latitude"])
        if isinstance(failure, Exception):
            raise failure
        if failure == "http error":
            response.status_code = 500
        elif failure == "no reading":
            response._content = b"{}"
        return response


@pytest.fixture
def api(monkeypatch):
    fake = FakeApi()
    monkeypatch.setattr(requests, "get", fake.get)
    return fake


@pytest.fixture
def saved_rows(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.duckdb")
    monkeypatch.setattr(storage, "DB_PATH", db_path)

    def read():
        with duckdb.connect(db_path) as connection:
            return connection.execute(
                "SELECT city, strftime(observed_at, '%Y-%m-%dT%H:%M') "
                "FROM weather_readings ORDER BY city"
            ).fetchall()

    return read


def test_all_cities_are_saved_in_utc(api, saved_rows):
    weather_pipeline.main()

    assert api.requested_timezones == ["GMT"] * 3
    assert saved_rows() == [
        ("London", OBSERVED_AT),
        ("New York", OBSERVED_AT),
        ("Tokyo", OBSERVED_AT),
    ]


def test_local_times_are_printed(api, saved_rows, capsys):
    weather_pipeline.main()

    output = capsys.readouterr().out
    assert "New York at 2026-07-01 16:00 local time" in output
    assert "London at 2026-07-01 21:00 local time" in output
    assert "Tokyo at 2026-07-02 05:00 local time" in output


@pytest.mark.parametrize(
    "failure", [requests.ConnectionError("offline"), "http error", "no reading"]
)
def test_one_failed_city_does_not_stop_the_others(api, saved_rows, failure):
    new_york = weather_pipeline.CITIES[0]
    api.failing_latitudes[new_york.latitude] = failure

    with pytest.raises(SystemExit) as error:
        weather_pipeline.main()

    # A string exit code is printed to stderr and exits with status 1.
    assert error.value.code == "Could not fetch weather for: New York"
    assert [city for city, _ in saved_rows()] == ["London", "Tokyo"]


def test_rerunning_does_not_create_duplicates(api, saved_rows):
    weather_pipeline.main()
    weather_pipeline.main()

    assert len(saved_rows()) == 3
