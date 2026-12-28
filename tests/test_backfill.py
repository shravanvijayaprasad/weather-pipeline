import duckdb
import requests

from weather_pipeline import backfill, storage


def test_backfill_saves_each_hour_once(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.duckdb")
    monkeypatch.setattr(storage, "DB_PATH", db_path)

    def fake_get(url, params, timeout):
        response = requests.Response()
        response.status_code = 200
        response._content = b"""{"hourly": {
            "time": ["2026-12-26T00:00", "2026-12-26T01:00"],
            "temperature_2m": [1.5, 2.5],
            "wind_speed_10m": [10.0, 20.0]
        }}"""
        return response

    monkeypatch.setattr(requests, "get", fake_get)

    backfill.main()
    backfill.main()

    with duckdb.connect(db_path) as connection:
        rows = connection.execute(
            "SELECT temperature_c, wind_speed_kmh FROM weather_readings "
            "WHERE city = 'London' ORDER BY observed_at"
        ).fetchall()
        total = connection.execute("SELECT count(*) FROM weather_readings").fetchone()
    assert rows == [(1.5, 10.0), (2.5, 20.0)]
    assert total == (6,)
