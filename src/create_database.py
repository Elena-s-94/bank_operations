"""Создание таблиц в базе данных."""

import psycopg2

from config import DB_CONFIG

CREATE_COUNTRY_TABLE = """
CREATE TABLE IF NOT EXISTS countries (
    country_id SERIAL PRIMARY KEY,
    country_name VARCHAR(100) NOT NULL UNIQUE,
    min_lat DOUBLE PRECISION,
    max_lat DOUBLE PRECISION,
    min_lon DOUBLE PRECISION,
    max_lon DOUBLE PRECISION
);
"""

CREATE_AEROPLANE_TABLE = """
CREATE TABLE IF NOT EXISTS aeroplanes (
    icao24 VARCHAR(12) PRIMARY KEY,
    callsign VARCHAR(20),
    origin_country VARCHAR(100),
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    velocity DOUBLE PRECISION,
    on_ground BOOLEAN,
    country_id INT REFERENCES countries(country_id) ON DELETE CASCADE
);
"""


def create_tables() -> None:
    """Создаёт таблицы countries и aeroplanes, если их ещё нет."""
    conn = psycopg2.connect(**DB_CONFIG)
    with conn.cursor() as cur:
        cur.execute(CREATE_COUNTRY_TABLE)
        cur.execute(CREATE_AEROPLANE_TABLE)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("Таблицы созданы.")
