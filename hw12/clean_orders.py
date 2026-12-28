import pandas as pd


def clean_orders(raw):
    """Очищает заказы и рассчитывает выручку по каждой строке."""
    orders = raw.copy()

    orders["created_at"] = pd.to_datetime(
        orders["created_at"], errors="coerce"
    )

    orders["city"] = orders["city"].astype("string").str.strip().str.title()
    orders["status"] = orders["status"].astype("string").str.strip().str.lower()

    orders["quantity"] = pd.to_numeric(
        orders["quantity"], errors="coerce"
    )

    price = (
        orders["price"]
        .astype("string")
        .str.replace("−", "-", regex=False)
        .str.replace(r"[^\d,.-]", "", regex=True)
        .str.replace(",", ".", regex=False)
    )

    orders["price"] = pd.to_numeric(price, errors="coerce")

    orders = orders.dropna(
        subset=["created_at", "city", "quantity", "price"]
    )

    valid = (
        (orders["city"] != "")
        & (orders["quantity"] > 0)
        & (orders["price"] > 0)
    )

    orders = orders.loc[valid].copy()

    # Расчёт выручки
    orders["revenue"] = orders["quantity"] * orders["price"]

    # Сброс индекса
    return orders.reset_index(drop=True)

if __name__ == "__main__":
    # Исходные данные 
    raw = pd.DataFrame({
        "order_id": [101, 102, 103, 104, 105],
        "created_at": [
            "2026-10-01",
            "2026-10-02",
            "2026-10-03",
            "неизвестно",
            "2026-10-05",
        ],
        "city": [" Москва ", "санкт-петербург", "Казань", "Москва", None],
        "category": ["книги", "игры", "книги", "игры", "книги"],
        "quantity": ["2", "1", "—", "3", "1"],
        "price": ["1 250 ₽", "990 ₽", "800 ₽", "0 ₽", "500 ₽"],
        "status": [
            " Оплачен ",
            "ОПЛАЧЕН",
            "оплачен",
            "отменен",
            "оплачен",
        ],
        "customer_id": [1, 2, 3, 4, 5],
    })

    source = raw.copy(deep=True)

    clean = clean_orders(raw)

    assert raw.equals(source)
    assert clean["order_id"].tolist() == [101, 102]
    assert clean["city"].tolist() == ["Москва", "Санкт-Петербург"]
    assert clean["status"].tolist() == ["оплачен", "оплачен"]
    assert clean["revenue"].tolist() == [2500, 990]
    assert str(clean["created_at"].dtype).startswith("datetime64")
    assert clean.index.tolist() == [0, 1]
    assert (clean["quantity"] > 0).all()
    assert (clean["price"] > 0).all()
    assert clean["revenue"].sum() == 3490

    # Вывод результатов
    print("Original data:")
    print(raw.to_string(index=False))

    print("\nCleaned data:")
    print(clean.to_string(index=False))

    print("\nТесты пройдены")