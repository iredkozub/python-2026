import pandas as pd

def monthly_category_pivot(orders):
    paid = orders.loc[orders["status"] == "оплачен"].copy()
    paid["month"] = paid["created_at"].dt.to_period("M")

    return paid.pivot_table(
        index="month",
        columns="category",
        values="revenue",
        aggfunc="sum",
        fill_value=0,
    )

# Тестовые данные 
if __name__ == "__main__":
    orders = pd.DataFrame({
        "created_at": pd.to_datetime([
            "2026-10-01",
            "2026-10-05",
            "2026-10-15",
            "2026-11-02",
            "2026-11-12",
            "2026-11-20",
            "2026-11-25",
        ]),
        "category": [
            "книги", "игры", "техника",
            "книги", "игры", "техника", "игры",
        ],
        "status": [
            "оплачен", "оплачен", "оплачен",
            "оплачен", "оплачен", "оплачен", "отменен",
        ],
        "revenue": [2500, 990, 1500, 3000, 1200, 4500, 800],
    })

    pivot = monthly_category_pivot(orders)
    print(pivot)

    # По генерированным данным в ноябре выручка составила 8700 руб., в октябре — 4990 руб.
    # Наибольший вклад в рост выручки внесла категория "техника":
    # продажи увеличились на 3000 руб., что составляет около 81% прироста (в категории относительно приросту во всей выручке).