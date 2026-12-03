"""Получение данных из внешних API: Nominatim и OpenSky Network."""

import requests

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OPENSKY_URL = "https://opensky-network.org/api/states/all"
USER_AGENT = "aircraft-tracker-course-project"

# По критерию в таблице должно быть не меньше 10 стран — берём 12 с запасом.
COUNTRIES = [
    "Russia", "Germany", "France", "Spain", "Italy",
    "Poland", "Turkey", "Sweden", "Greece", "Portugal",
    "Norway", "Finland",
]


def get_country_bbox(country: str) -> dict | None:
    """Возвращает bounding box воздушного пространства страны.

    Args:
        country: название страны на английском.

    Returns:
        Словарь с границами {'min_lat', 'max_lat', 'min_lon', 'max_lon'}
        или None, если страна не найдена.
    """
    response = requests.get(
        NOMINATIM_URL,
        params={"q": country, "format": "json", "limit": 1},
        headers={"User-Agent": USER_AGENT},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    if not data:
        return None

    # Nominatim возвращает bbox в порядке:
    # [мин. широта, макс. широта, мин. долгота, макс. долгота]
    bbox = data[0]["boundingbox"]
    return {
        "min_lat": float(bbox[0]),
        "max_lat": float(bbox[1]),
        "min_lon": float(bbox[2]),
        "max_lon": float(bbox[3]),
    }


def get_aeroplanes_in_bbox(bbox: dict) -> list[dict]:
    """Получает список самолётов в воздушном пространстве региона.

    Args:
        bbox: границы региона {'min_lat', 'max_lat', 'min_lon', 'max_lon'}.

    Returns:
        Список словарей с данными о самолётах. Пустой список, если API
        не вернул данные (лимит запросов) или в регионе никого нет.
    """
    response = requests.get(
        OPENSKY_URL,
        params={
            "lamin": bbox["min_lat"],
            "lamax": bbox["max_lat"],
            "lomin": bbox["min_lon"],
            "lomax": bbox["max_lon"],
        },
        timeout=15,
    )
    response.raise_for_status()
    states = response.json().get("states") or []

    aeroplanes = []
    for state in states:
        aeroplanes.append({
            "icao24": state[0],
            "callsign": (state[1] or "").strip() or None,
            "origin_country": state[2],
            "longitude": state[5],
            "latitude": state[6],
            "velocity": state[9],
            "on_ground": state[8],
        })
    return aeroplanes
