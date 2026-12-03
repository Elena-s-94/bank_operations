"""Класс DBManager для работы с данными о странах и самолётах."""

import psycopg2

from config import DB_CONFIG


class DBManager:
    """Обёртка над подключением к PostgreSQL для запросов к данным проекта."""

    def __init__(self, **conn_params) -> None:
        """Инициализирует соединение с базой данных.

        Args:
            **conn_params: параметры подключения; по умолчанию берутся
            из config.DB_CONFIG.
        """
        self.conn = psycopg2.connect(**(conn_params or DB_CONFIG))

    def close(self) -> None:
        """Закрывает соединение с базой данных."""
        self.conn.close()

    def get_countries_and_aeroplanes_count(self) -> list[tuple]:
        """Возвращает список всех стран и количество самолётов в их
        воздушных пространствах.

        Страны без самолётов тоже включаются со счётчиком 0 (LEFT JOIN).

        Returns:
            Список кортежей (country_name, aeroplanes_count).
        """
        query = """
            SELECT c.country_name, COUNT(a.icao24) AS aeroplanes_count
            FROM countries c
            LEFT JOIN aeroplanes a ON a.country_id = c.country_id
            GROUP BY c.country_name
            ORDER BY aeroplanes_count DESC;
        """
        with self.conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()

    def get_all_aeroplanes(self) -> list[tuple]:
        """Возвращает список всех воздушных судов с полной информацией.

        Returns:
            Список кортежей: (icao24, callsign, origin_country, longitude,
            latitude, velocity, on_ground, country_name).
        """
        query = """
            SELECT a.icao24, a.callsign, a.origin_country, a.longitude,
                   a.latitude, a.velocity, a.on_ground, c.country_name
            FROM aeroplanes a
            JOIN countries c ON a.country_id = c.country_id
            ORDER BY a.icao24;
        """
        with self.conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()

    def get_avg_speed(self) -> float:
        """Возвращает среднюю скорость по самолётам.

        Returns:
            Среднее значение velocity или 0.0, если данных нет.
        """
        query = "SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL;"
        with self.conn.cursor() as cur:
            cur.execute(query)
            result = cur.fetchone()[0]
            return float(result) if result is not None else 0.0

    def get_aeroplanes_with_higher_speed(self) -> list[tuple]:
        """Возвращает самолёты, у которых скорость выше средней.

        Returns:
            Список кортежей (icao24, callsign, velocity), отсортированный
            по убыванию скорости.
        """
        query = """
            SELECT icao24, callsign, velocity
            FROM aeroplanes
            WHERE velocity > (SELECT AVG(velocity) FROM aeroplanes
                              WHERE velocity IS NOT NULL)
            ORDER BY velocity DESC;
        """
        with self.conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[tuple]:
        """Возвращает самолёты, в позывном которых содержатся переданные
        символы.

        Поиск регистронезависимый: 'ACA' найдёт самолёты авиакомпании
        Air Canada (позывные вида 'ACA123').

        Args:
            keyword: подстрока для поиска в позывном (callsign).

        Returns:
            Список кортежей (icao24, callsign, origin_country, country_name).
        """
        query = """
            SELECT a.icao24, a.callsign, a.origin_country, c.country_name
            FROM aeroplanes a
            JOIN countries c ON a.country_id = c.country_id
            WHERE a.callsign ILIKE %s
            ORDER BY a.callsign;
        """
        with self.conn.cursor() as cur:
            cur.execute(query, (f"%{keyword}%",))
            return cur.fetchall()
