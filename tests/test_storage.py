import duckdb

from weather_pipeline import storage


def test_same_reading_is_saved_once(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.duckdb")
    monkeypatch.setattr(storage, "DB_PATH", db_path)
    reading = {
        "time": "2026-12-26T00:00",
        "temperature_2m": 0.1,
        "wind_speed_10m": 19.8,
    }

    storage.save_reading("New York", reading)
    storage.save_reading("New York", reading)

    with duckdb.connect(db_path) as connection:
        row_count = connection.execute(
            "SELECT count(*) FROM weather_readings"
        ).fetchone()[0]
    assert row_count == 1
