from contextlib import contextmanager


class ErrorCollector:
    """Собирает ошибки при обработке последовательности данных."""

    def __init__(self, *exc_types):
        self.exc_types = exc_types or (Exception,)
        self.errors = []

    @contextmanager
    def catch(self, item):
        """Сохраняет выбранные исключения вместе с исходным элементом."""
        try:
            yield
        except self.exc_types as error:
            error.add_note(f"при обработке {item!r}")
            self.errors.append((item, error))

    def __bool__(self):
        """Показывает, были ли собраны ошибки."""
        return bool(self.errors)

    def raise_if_any(self, message="Batch processing errors"):
        """Объединяет накопленные ошибки в одну группу."""
        if self.errors:
            exceptions = [error for _, error in self.errors]
            raise ExceptionGroup(message, exceptions)

def read_sales(path, collector):
    """Читает продажи и передаёт ошибочные строки сборщику."""
    header_skipped = False

    with open(path, encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            # Пропускаем пустые строки и комментарии
            if not line or line.startswith("#"):
                continue

            # Пропускаем заголовок
            if not header_skipped:
                header_skipped = True
                continue

            # Обрабатываем строку с помощью сборщика ошибок
            row = None

            with collector.catch((line_number, line)):
                date, category, product, qty, price = line.split(",")

                row = {
                    "date": date,
                    "category": category,
                    "product": product,
                    "qty": int(qty),
                    "price": float(price),
                }

            if row is not None:
                yield row

# В предыдущей реализации ошибочные строки сохранялись в обычном
# списке в виде пар из номера строки и её содержимого. Такой подход
# не сохраняет информацию о причине возникновения ошибки
#
# ErrorCollector позволяет сохранять объекты исключений,
# добавлять к ним пояснения и объединять их в ExceptionGroup.
#
# Недостатком нового подхода является больший расход памяти
# при накоплении большого количества объектов исключений

if __name__ == "__main__":
    from pathlib import Path
    from tempfile import TemporaryDirectory

    def process(x):
        if x < 0:
            raise ValueError(f"Negative number: {x}")
        if x == 0:
            raise ZeroDivisionError("Division by zero")
        return 10 / x

    # Проверка пустого сборщика
    empty = ErrorCollector()
    assert not empty
    empty.raise_if_any()

    # Проверка перехвата исключений по умолчанию
    with empty.catch("abc"):
        int("abc")

    assert isinstance(empty.errors[0][1], ValueError)

    # Проверка продолжения обработки после ошибок
    collector = ErrorCollector(ValueError, ZeroDivisionError)
    results = []

    for x in [5, -1, 2, 0, -7]:
        with collector.catch(x):
            results.append(process(x))

    assert results == [2.0, 5.0]
    assert bool(collector)
    assert [item for item, _ in collector.errors] == [-1, 0, -7]
    assert collector.errors[0][1].__notes__ == ["при обработке -1"]

    # Проверка передачи исключения неподдерживаемого типа
    other = ErrorCollector(ValueError)

    try:
        with other.catch("x"):
            raise TypeError("Unexpected type")
    except TypeError:
        pass
    else:
        raise AssertionError("Сборщик подавил TypeError")

    assert not other

    # Проверка группировки исключений
    counts = {}

    try:
        collector.raise_if_any()
    except* ValueError as group:
        counts["value"] = len(group.exceptions)
    except* ZeroDivisionError as group:
        counts["zero"] = len(group.exceptions)

    assert counts == {"value": 2, "zero": 1}

    # Проверка чтения продаж из CSV-файла
    sample = """# выгрузка продаж
date,category,product,qty,price

2026-10-01,books,Dune,2,500
2026-10-01,food,tea,3,120.5
2026-10-02,books,Solaris,1,450
# комментарий посреди файла
2026-10-02,food,coffee,много,300
2026-10-02,toys,ball,4,250
2026-10-03,food,tea,10,120.5
2026-10-03,books,Dune
"""

    with TemporaryDirectory() as folder:
        path = Path(folder) / "sales.csv"
        path.write_text(sample, encoding="utf-8")

        sales_errors = ErrorCollector(ValueError)
        rows = list(read_sales(path, sales_errors))

    # Проверка корректных записей
    assert len(rows) == 5
    assert rows[1]["qty"] == 3 and rows[1]["price"] == 120.5
    assert rows[3]["product"] == "ball"

    # Проверка ошибочных записей
    assert [item[0] for item, _ in sales_errors.errors] == [8, 11]
    assert all(isinstance(e, ValueError) for _, e in sales_errors.errors)

    print("Тесты пройдены")