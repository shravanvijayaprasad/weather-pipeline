import duckdb

DB_PATH = "weather.duckdb"

# observed_at is in UTC.
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS weather_readings (
    city VARCHAR,
    observed_at TIMESTAMP,
    temperature_c DOUBLE,
    wind_speed_kmh DOUBLE,
    PRIMARY KEY (city, observed_at)
)
"""

INSERT_SQL = """
INSERT INTO weather_readings VALUES (?, ?, ?, ?)
ON CONFLICT DO NOTHING
"""


def save_reading(city: str, current: dict) -> None:
    save_readings(city, [current])


def save_readings(city: str, readings: list[dict]) -> None:
    rows = []
    for reading in readings:
        rows.append(
            [
                city,
                reading["time"],
                reading["temperature_2m"],
                reading["wind_speed_10m"],
            ]
        )
    with duckdb.connect(DB_PATH) as connection:
        connection.execute(CREATE_TABLE_SQL)
        connection.executemany(INSERT_SQL, rows)


def show_readings() -> None:
    with duckdb.connect(DB_PATH) as connection:
        connection.execute(CREATE_TABLE_SQL)
        connection.table("weather_readings").show()
