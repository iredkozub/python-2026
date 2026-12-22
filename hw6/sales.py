import heapq
import random
import tracemalloc
import types
from datetime import date, timedelta

def read_sales(path, errors=None):
    """Читает данные о продажах и пропускает некорректные строки."""
    header_skipped = False

    with open(path, encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            # Пропускает пустые строки и комментарии
            if not line or line.startswith("#"):
                continue

            # Пропускает заголовок
            if not header_skipped:
                header_skipped = True
                continue

            try:
                date, category, product, qty, price = line.split(",")

                yield {
                    "date": date,
                    "category": category,
                    "product": product,
                    "qty": int(qty),
                    "price": float(price),
                }

            except ValueError:
                if errors is not None:
                    errors.append((line_number, line))


def daily_revenue(rows):
    """Рассчитывает выручку за каждый день."""
    current_date = None
    total = 0.0

    for row in rows:
        date = row["date"]

        # При смене даты выдает результат предыдущего дня
        if current_date is not None and date != current_date:
            yield current_date, round(total, 2)
            total = 0.0

        current_date = date
        total += row["qty"] * row["price"]

    # Выдает результат последнего дня
    if current_date is not None:
        yield current_date, round(total, 2)


def running_revenue(daily):
    """Рассчитывает выручку нарастающим итогом."""
    total = 0.0

    for date, revenue in daily:
        total += revenue
        yield date, round(total, 2)


def revenue_by_category(rows):
    """Рассчитывает суммарную выручку по категориям."""
    result = {}

    for row in rows:
        category = row["category"]
        revenue = row["qty"] * row["price"]

        result[category] = result.get(category, 0) + revenue

    return result


def best_days(daily, n=3):
    """Возвращает n дней с наибольшей выручкой."""
    return heapq.nlargest(n, daily, key=lambda item: item[1])


def make_big(path="sales_big.csv", days=365, rows_per_day=3000):
    """Генерирует тестовую выгрузку продаж за год."""
    random.seed(0)

    cats = {
        "books": ["Dune", "Solaris"],
        "food": ["tea", "coffee"],
        "toys": ["ball", "lego"],
    }

    start = date(2025, 1, 1)

    with open(path, "w", encoding="utf-8") as file:
        file.write("date,category,product,qty,price\n")

        for d in range(days):
            day = (start + timedelta(days=d)).isoformat()

            for _ in range(rows_per_day):
                c = random.choice(list(cats))
                qty = random.randint(1, 5) if random.random() > 0.001 else "oops"

                file.write(
                    f"{day},{c},{random.choice(cats[c])},"
                    f"{qty},{random.randint(50, 900)}\n"
                )


SAMPLE = """# выгрузка продаж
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


if __name__ == "__main__":
    # Создание тестового файла
    with open("sales_sample.csv", "w", encoding="utf-8") as file:
        file.write(SAMPLE)

    # Проверка чтения и очистки данных
    errors = []
    rows = list(read_sales("sales_sample.csv", errors))

    assert len(rows) == 5
    assert rows[1] == {
        "date": "2026-10-01",
        "category": "food",
        "product": "tea",
        "qty": 3,
        "price": 120.5,
    }
    assert [no for no, _ in errors] == [8, 11]

    # Проверка ежедневной выручки
    daily = list(daily_revenue(read_sales("sales_sample.csv")))

    assert daily == [
        ("2026-10-01", 1361.5),
        ("2026-10-02", 1450.0),
        ("2026-10-03", 1205.0),
    ]

    # Проверка накопленной выручки
    assert list(running_revenue(iter(daily))) == [
        ("2026-10-01", 1361.5),
        ("2026-10-02", 2811.5),
        ("2026-10-03", 4016.5),
    ]

    # Проверка выручки по категориям
    assert revenue_by_category(read_sales("sales_sample.csv")) == {
        "books": 1450.0,
        "food": 1566.5,
        "toys": 1000.0,
    }

    # Проверка лучших дней
    assert best_days(daily_revenue(read_sales("sales_sample.csv")), 2) == [
        ("2026-10-02", 1450.0),
        ("2026-10-01", 1361.5),
    ]

    # Проверка типа генераторов
    assert isinstance(read_sales("sales_sample.csv"), types.GeneratorType)
    assert isinstance(daily_revenue([]), types.GeneratorType)
    assert isinstance(running_revenue([]), types.GeneratorType)

    # Дополнительные проверки на пустых данных
    assert list(daily_revenue([])) == []
    assert list(running_revenue([])) == []
    assert revenue_by_category([]) == {}
    assert best_days([]) == []

    print("Все тесты пройдены")




    # Генерация большого тестового файла
    print("Генерация файла...")
    make_big()

    # Измерение пикового потребления памяти
    print("Обработка файла...")
    tracemalloc.start()

    top_days = best_days(daily_revenue(read_sales("sales_big.csv")))

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print("Лучшие дни:", top_days)
    print(f"Пиковая память: {peak / 1024:.2f} КиБ")

    assert peak < 1_000_000


# Результат проверки на большом файле:
# Количество записей: 1 095 000.
# Пиковое потребление памяти: 35,57 КиБ.
# Требование по памяти выполнено.

# Функция daily_revenue предполагает, что данные отсортированы по дате.
# Если записи не упорядочены, продажи за один день могут находиться
# в разных частях файла. В этом случае функция выдаст несколько
# отдельных сумм для одной даты вместо общей дневной выручки.

# Для обработки неупорядоченного файла можно использовать словарь,
# где ключом является дата, а значением — накопленная выручка.
# После обработки файла можно отсортировать ключи по датам.
# Дополнительная память возрастет с O(1) до O(k),
# где k - количество уникальных дат.