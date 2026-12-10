"""Хранение записей, поиск по дате и работа с метками в SQLite."""

import json
import sqlite3
from datetime import date

from .entry import Entry, SavedEntry, parse_date, require_entry_number


def read_tags(raw_tags: str) -> tuple[str, ...]:
    """Восстанавливает метки из поля tags таблицы entries.

    :param raw_tags: JSON-строка со списком непустых текстовых меток.
    :return: Кортеж меток в порядке их хранения.
    :raises ValueError: JSON повреждён или данные имеют неверный формат.
    """
    tags = json.loads(raw_tags)
    if not isinstance(tags, list) or any(
        not isinstance(tag, str) or not tag.strip() for tag in tags
    ):
        raise ValueError("Повреждён список меток записи.")
    return tuple(tags)


def restore_entry(row: tuple[int, str, str, str]) -> SavedEntry:
    """Собирает объект записи из результата запроса к SQLite.

    :param row: Номер, дата в формате ГГГГ-ММ-ДД, текст и JSON со списком меток.
    :return: Объект SavedEntry с номером из таблицы.
    :raises ValueError: Поля строки не прошли проверку.
    """
    number, day, text, raw_tags = row
    return SavedEntry(number, parse_date(day), text, read_tags(raw_tags))


class Diary:
    """Добавляет, ищет и удаляет записи в открытой базе SQLite."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        """Подготавливает таблицу entries в выбранной базе дневника.

        :param connection: Открытое соединение SQLite. Его закрывает вызывающий код.
        :raises sqlite3.Error: SQLite не удалось подготовить таблицу.
        """
        self.__connection = connection
        with self.__connection:
            self.__connection.execute(
                """CREATE TABLE IF NOT EXISTS entries (
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       day TEXT NOT NULL,
                       body TEXT NOT NULL,
                       tags TEXT NOT NULL
                   )"""
            )

    def add(self, entry: Entry) -> int:
        """Сохраняет запись в таблице entries.

        :param entry: Объект Entry с датой, текстом и метками.
        :return: Целый номер новой записи. Его можно передать в get и delete.
        :raises sqlite3.Error: SQLite не удалось добавить запись.
        """
        with self.__connection:
            cursor = self.__connection.execute(
                "INSERT INTO entries (day, body, tags) VALUES (?, ?, ?)",
                (
                    entry.day.isoformat(),
                    entry.text,
                    json.dumps(entry.tags, ensure_ascii=False),
                ),
            )
        assert cursor.lastrowid is not None
        return cursor.lastrowid

    def find(self, day: date) -> list[SavedEntry]:
        """Находит записи за один календарный день.

        :param day: Дата, за которую нужно получить записи.
        :return: Список SavedEntry в порядке добавления. Если совпадений нет,
            возвращается пустой список.
        """
        rows = self.__connection.execute(
            "SELECT id, day, body, tags FROM entries WHERE day = ? ORDER BY id",
            (day.isoformat(),),
        )
        return [restore_entry(row) for row in rows]

    def get(self, number: int) -> SavedEntry:
        """Находит запись по её постоянному номеру.

        :param number: Целый положительный номер записи.
        :return: Сохранённая запись с датой, текстом, метками и номером.
        :raises ValueError: Номер недопустим или запись отсутствует.
        """
        require_entry_number(number)
        row = self.__connection.execute(
            "SELECT id, day, body, tags FROM entries WHERE id = ?", (number,)
        ).fetchone()
        if row is None:
            raise ValueError(f"Запись №{number} не найдена.")
        return restore_entry(row)

    def delete(self, number: int) -> None:
        """Удаляет одну запись из базы дневника.

        :param number: Целый положительный номер удаляемой записи.
        :return: None после успешного удаления.
        :raises ValueError: Номер недопустим или запись отсутствует.
        """
        require_entry_number(number)
        with self.__connection:
            cursor = self.__connection.execute(
                "DELETE FROM entries WHERE id = ?", (number,)
            )
            if cursor.rowcount == 0:
                raise ValueError(f"Запись №{number} не найдена.")

    def tags(self) -> list[str]:
        """Собирает метки всех записей в базе.

        :return: Отсортированный список уникальных меток. Для дневника без
            меток возвращается пустой список.
        """
        names: set[str] = set()
        for (raw_tags,) in self.__connection.execute("SELECT tags FROM entries"):
            names.update(read_tags(raw_tags))
        return sorted(names)
