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
    with duckdb.connect(DB_PATH) as connection:
        connection.execute(CREATE_TABLE_SQL)
        connection.execute(
            INSERT_SQL,
            [
                city,
                current["time"],
                current["temperature_2m"],
                current["wind_speed_10m"],
            ],
        )


def show_readings() -> None:
    with duckdb.connect(DB_PATH) as connection:
        connection.execute(CREATE_TABLE_SQL)
        connection.table("weather_readings").show()
