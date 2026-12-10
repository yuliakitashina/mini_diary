#!/usr/bin/env python3
"""Командная строка мини-дневника: параметры, выполнение команд и вывод."""

import argparse
import sqlite3
import sys
from contextlib import closing

import mini_diary


def build_parser() -> argparse.ArgumentParser:
    """Описывает параметры командной строки.

    :return: Парсер с параметром --file и командами add, find, mood, delete, tags.
    """
    parser = argparse.ArgumentParser(prog="mini_diary", description="Личный мини-дневник")
    parser.add_argument("--file", default="diary.sqlite3", help="файл дневника SQLite")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="добавить запись")
    add.add_argument("date", help="дата записи в формате ГГГГ-ММ-ДД")
    add.add_argument("text", help="текст записи")
    add.add_argument("--tags", nargs="+", default=[], help="метки через пробел")
    find = commands.add_parser("find", help="найти записи за указанную дату")
    find.add_argument("date", help="дата в формате ГГГГ-ММ-ДД")
    mood = commands.add_parser("mood", help="оценить настроение записи")
    mood.add_argument("number", type=int, help="номер записи")
    delete = commands.add_parser("delete", help="удалить запись по номеру")
    delete.add_argument("number", type=int, help="номер записи")
    commands.add_parser("tags", help="вывести все используемые метки")
    return parser


def run_cli() -> None:
    """Выполняет команду, указанную в аргументах командной строки.

    Параметр --file задаёт путь к базе. По умолчанию используется diary.sqlite3
    в текущей папке. Без аргументов программа выводит справку.

    :return: None после успешного выполнения команды.
    :raises SystemExit: При неверных аргументах или ошибке работы с дневником
        программа сообщает причину и завершает работу с кодом 2.
    """
    parser = build_parser()
    if len(sys.argv) == 1:
        parser.print_help()
        return
    args = parser.parse_args()
    try:
        with closing(sqlite3.connect(args.file)) as connection:
            diary = mini_diary.Diary(connection)
            match args.command:
                case "add":
                    entry = mini_diary.Entry(
                        mini_diary.parse_date(args.date), args.text, tuple(args.tags)
                    )
                    print(f"Добавлена запись №{diary.add(entry)}.")
                case "find":
                    entries = diary.find(mini_diary.parse_date(args.date))
                    if not entries:
                        print("За эту дату записей нет.")
                    for entry in entries:
                        print(entry)
                case "mood":
                    print("Настроение:", mini_diary.analyze_mood(diary.get(args.number).text))
                case "delete":
                    diary.delete(args.number)
                    print(f"Удалена запись №{args.number}.")
                case "tags":
                    print(", ".join(diary.tags()) or "Меток пока нет.")
    except (sqlite3.Error, ValueError, OverflowError) as error:
        parser.exit(2, f"Ошибка: {error}\n")


if __name__ == "__main__":
    run_cli()
