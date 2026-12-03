"""Заполнение таблиц данными из внешних API."""

import psycopg2

from config import DB_CONFIG
from api import COUNTRIES, get_country_bbox, get_aeroplanes_in_bbox

INSERT_COUNTRY = """
INSERT INTO countries (country_name, min_lat, max_lat, min_lon, max_lon)
VALUES (%(country_name)s, %(min_lat)s, %(max_lat)s, %(min_lon)s, %(max_lon)s)
ON CONFLICT (country_name) DO NOTHING
RETURNING country_id;
"""

UPSERT_AEROPLANE = """
INSERT INTO aeroplanes (icao24, callsign, origin_country, longitude,
                        latitude, velocity, on_ground, country_id)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (icao24) DO UPDATE
SET callsign = EXCLUDED.callsign,
    longitude = EXCLUDED.longitude,
    latitude = EXCLUDED.latitude,
    velocity = EXCLUDED.velocity,
    on_ground = EXCLUDED.on_ground,
    country_id = EXCLUDED.country_id;
"""


def fill_database() -> None:
    """Заполняет таблицы стран и самолётов данными из API."""
    conn = psycopg2.connect(**DB_CONFIG)
    with conn.cursor() as cur:
        # Сначала заполняем страны: самолётам нужен country_id
        for country in COUNTRIES:
            bbox = get_country_bbox(country)
            if bbox is None:
                print(f"Страна {country} не найдена, пропускаю.")
                continue

            cur.execute(INSERT_COUNTRY, {"country_name": country, **bbox})
            row = cur.fetchone()
            country_id = row[0] if row else None

            if country_id is None:
                # Страна уже есть в базе — берём её id повторным запросом
                cur.execute(
                    "SELECT country_id FROM countries WHERE country_name = %s;",
                    (country,),
                )
                country_id = cur.fetchone()[0]

            # Затем самолёты в воздушном пространстве этой страны
            for plane in get_aeroplanes_in_bbox(bbox):
                cur.execute(UPSERT_AEROPLANE, (
                    plane["icao24"],
                    plane["callsign"],
                    plane["origin_country"],
                    plane["longitude"],
                    plane["latitude"],
                    plane["velocity"],
                    plane["on_ground"],
                    country_id,
                ))
    conn.commit()
    conn.close()


if __name__ == "__main__":
    fill_database()
    print("Данные загружены.")
