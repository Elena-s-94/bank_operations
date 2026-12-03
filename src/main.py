"""Точка входа: создание таблиц, загрузка данных и демонстрация DBManager."""

from create_database import create_tables
from fill_database import fill_database
from db_manager import DBManager


def main() -> None:
    """Выполняет полный цикл: создание БД, загрузка данных, вывод отчётов."""
    create_tables()
    fill_database()

    db = DBManager()
    try:
        print("Страны и количество самолётов:")
        for country, count in db.get_countries_and_aeroplanes_count():
            print(f"  {country}: {count}")

        avg = db.get_avg_speed()
        print(f"\nСредняя скорость: {avg:.2f}")
        print(f"Самолётов быстрее средней: {len(db.get_aeroplanes_with_higher_speed())}")

        print("\nПример поиска по позывному 'ACA':")
        for row in db.get_aeroplanes_with_keyword("ACA"):
            print(row)
    finally:
        db.close()


if __name__ == "__main__":
    main()
