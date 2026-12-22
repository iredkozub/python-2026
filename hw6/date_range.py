from datetime import date, timedelta


class DateRange:
    """Диапазон дат с заданным шагом в днях."""

    def __init__(self, start, stop, step=1):
        if step <= 0:
            raise ValueError("Шаг должен быть положительным")

        self.start = start
        self.stop = stop
        self.step = step

        # Диапазон смещений относительно начальной даты
        self.offsets = range(0, (stop - start).days, step)


    def __iter__(self):
        """Последовательно возвращает даты диапазона."""
        for offset in self.offsets:
            yield self.start + timedelta(days=offset)

    def __len__(self):
        """Возвращает количество дат в диапазоне."""
        return len(self.offsets)

    def __reversed__(self):
        """Возвращает даты в обратном порядке."""
        for offset in reversed(self.offsets):
            yield self.start + timedelta(days=offset)


    def __getitem__(self, index):
        """Возвращает дату по индексу или новый диапазон при срезе."""
        if isinstance(index, slice):
            offsets = self.offsets[index]

            if offsets.step < 0:
                raise ValueError("Шаг среза должен быть положительным")

            start_offset = min(offsets.start, self.offsets.stop)
            stop_offset = min(offsets.stop, self.offsets.stop)

            return DateRange(
                self.start + timedelta(days=start_offset),
                self.start + timedelta(days=stop_offset),
                offsets.step,
            )

        return self.start + timedelta(days=self.offsets[index])

    def __contains__(self, value):
        """Проверяет принадлежность даты диапазону без перебора."""
        if not isinstance(value, date):
            return False

        return (value - self.start).days in self.offsets


    def __repr__(self):
        """Возвращает строковое представление диапазона."""
        return f"DateRange({self.start!r}, {self.stop!r}, {self.step})"

    def __eq__(self, other):
        """Сравнивает диапазоны по их параметрам."""
        if not isinstance(other, DateRange):
            return NotImplemented

        return (
            self.start == other.start
            and self.stop == other.stop
            and self.step == other.step
        )


if __name__ == "__main__":
    r = DateRange(date(2026, 10, 1), date(2026, 10, 11), 3)

    # Проверка последовательности дат
    assert list(r) == [
        date(2026, 10, 1),
        date(2026, 10, 4),
        date(2026, 10, 7),
        date(2026, 10, 10),
    ]

    # Повторный обход и вложенные циклы
    assert list(r) == list(r)
    assert sum(1 for a in r for b in r) == 16

    # Проверка длины диапазона
    assert len(r) == 4
    assert len(DateRange(date(2026, 1, 1), date(2026, 1, 1))) == 0
    assert len(DateRange(date(2026, 1, 5), date(2026, 1, 1))) == 0

    # Проверка индексации
    assert r[0] == date(2026, 10, 1)
    assert r[-1] == date(2026, 10, 10)

    try:
        r[4]
        assert False, "Ожидалась ошибка IndexError"
    except IndexError:
        pass

    # Проверка принадлежности
    assert date(2026, 10, 7) in r
    assert date(2026, 10, 8) not in r
    assert date(2026, 10, 13) not in r

    # Проверка обратного обхода
    assert list(reversed(r))[0] == date(2026, 10, 10)

    # Проверка строкового представления
    assert repr(r) == (
        "DateRange(datetime.date(2026, 10, 1), "
        "datetime.date(2026, 10, 11), 3)"
    )

    # Проверка равенства
    assert DateRange(date(2026, 1, 1), date(2026, 1, 3)) == DateRange(
        date(2026, 1, 1), date(2026, 1, 3)
    )

    # Проверка большого диапазона
    big = DateRange(date(1, 1, 1), date(9999, 12, 31))
    assert date(2026, 10, 17) in big
    assert len(big) == 3652058

    # Дополнительное задание: проверка срезов
    s = r[1:3]
    assert isinstance(s, DateRange)
    assert list(s) == [date(2026, 10, 4), date(2026, 10, 7)]
    assert list(r[::2]) == [date(2026, 10, 1), date(2026, 10, 7)]

    # Дополнительные проверки граничных случаев
    assert list(r[1:1]) == []
    assert r != DateRange(r.start, r.stop, 2)

    for step in (0, -1):
        try:
            DateRange(r.start, r.stop, step)
            assert False, "Ожидалась ошибка ValueError"
        except ValueError:
            pass

    print("Все тесты успешно пройдены")