"""Запись дневника и её сохранённая версия с постоянным номером."""

from datetime import date


def require_entry_number(number: int) -> None:
    """Проверяет номер перед обращением к записи.

    :param number: Номер записи, целое число от 1.
    :raises ValueError: Передан другой тип (включая bool) или число меньше 1.
    """
    if type(number) is not int or number < 1:
        raise ValueError("Номер записи должен быть положительным целым числом.")


def parse_date(value: str) -> date:
    """Преобразует строку календарной даты в объект date.

    :param value: Дата в формате ГГГГ-ММ-ДД, например «2026-12-03».
    :return: Календарная дата, соответствующая строке.
    :raises ValueError: Нарушен формат или такой даты нет в календаре.
    """
    try:
        day = date.fromisoformat(value)
    except ValueError:
        raise ValueError("Укажите существующую дату в формате ГГГГ-ММ-ДД.") from None
    if day.isoformat() != value:
        raise ValueError("Укажите дату в формате ГГГГ-ММ-ДД.")
    return day


class Entry:
    """Хранит дату, текст и уникальные метки одной записи."""

    def __init__(self, day: date, text: str, tags: tuple[str, ...] = ()) -> None:
        """Создаёт запись и приводит метки к общему регистру.

        :param day: Календарная дата записи в виде объекта date.
        :param text: Текст записи. Пробелы по краям удаляются.
        :param tags: Кортеж меток в порядке ввода. По умолчанию пуст.
        :raises ValueError: Тип даты неверен, текст или метка пусты
            либо переданы значениями другого типа.
        """
        if type(day) is not date:
            raise ValueError("Для записи нужна календарная дата.")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Текст записи должен содержать хотя бы один символ.")
        clean_tags: list[str] = []
        for tag in tags:
            if not isinstance(tag, str) or not tag.strip():
                raise ValueError("Метка должна содержать хотя бы один символ.")
            name = tag.strip().casefold()
            if name not in clean_tags:
                clean_tags.append(name)
        self.__day = day
        self.__text = text.strip()
        self.__tags = tuple(clean_tags)

    @property
    def day(self) -> date:
        """Возвращает календарную дату записи как объект date."""
        return self.__day

    @property
    def text(self) -> str:
        """Возвращает текст записи без пробельных символов по краям."""
        return self.__text

    @property
    def tags(self) -> tuple[str, ...]:
        """Возвращает кортеж уникальных меток в порядке их первого появления."""
        return self.__tags


class SavedEntry(Entry):
    """Сохранённая запись с номером для просмотра и удаления."""

    def __init__(
        self, number: int, day: date, text: str, tags: tuple[str, ...] = ()
    ) -> None:
        """Создаёт запись с постоянным номером из базы дневника.

        :param number: Целый положительный номер, выданный SQLite.
        :param day: Календарная дата записи.
        :param text: Текст записи.
        :param tags: Кортеж меток. По умолчанию пуст.
        :raises ValueError: Номер или данные записи не проходят проверку.
        """
        super().__init__(day, text, tags)
        require_entry_number(number)
        self.__number = number

    @property
    def number(self) -> int:
        """Возвращает целый номер, под которым запись сохранена в дневнике."""
        return self.__number

    def __str__(self) -> str:
        """Возвращает строку с номером, датой и текстом, разделёнными знаком |.

        Если у записи есть метки, в конце строки они перечислены через запятую.
        """
        line = f"#{self.number} | {self.day.isoformat()} | {self.text}"
        if self.tags:
            line += " | " + ", ".join(self.tags)
        return line


if __name__ == "__main__":
    pass
