#!/usr/bin/env bash
echo "Запускаем mini_diary без аргументов. Должна появиться справка."
mini_diary || exit 1

database=$(mktemp) || exit 1
trap 'rm -f -- "$database"' EXIT

echo "add — добавляем запись с двумя метками"
mini_diary --file "$database" add 2026-12-03 "Я рада, что сдала работу." --tags учёба python || exit 1

echo "find — ищем запись за 3 декабря"
mini_diary --file "$database" find 2026-12-03 || exit 1

echo "mood — узнаём настроение записи №1"
mini_diary --file "$database" mood 1 || exit 1

echo "tags — выводим метки дневника"
mini_diary --file "$database" tags || exit 1

echo "delete — удаляем запись №1"
mini_diary --file "$database" delete 1 || exit 1

echo "find — проверяем, остались ли записи за эту дату"
mini_diary --file "$database" find 2026-12-03
