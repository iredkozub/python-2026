import warnings
from collections import deque
from itertools import zip_longest


def read_orders(path):
    """Читает заказы по одному, пропуская пустые строки."""
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line:
                yield line.split(",")


def totals_by_user(orders):
    """Суммирует заказы каждого пользователя в любом порядке."""
    totals = {}

    for user, amount in orders:
        totals[user] = totals.get(user, 0.0) + float(amount)

    return totals


def has_large_orders(orders, threshold=1000):
    """Проверяет, есть ли хотя бы один заказ дороже порога."""
    return any(float(amount) > threshold for _, amount in orders)


def vip_over_limit(totals, vip_users, vip_limits):
    """Возвращает VIP-клиентов, превысивших известный лимит."""
    result = []

    for user, limit in zip_longest(vip_users, vip_limits):
        if user is None:
            raise ValueError("Extra VIP limit without a user")

        if limit is None:
            warnings.warn(f"Missing VIP limit for {user}", stacklevel=2)
            continue

        if totals.get(user, 0) > limit:
            result.append(user)

    return result


def last_orders(path, n=5):
    """Возвращает последние n строк файла."""
    with open(path, encoding="utf-8") as file:
        return [line.strip() for line in deque(file, maxlen=n)]


def build_report(path, vip_users, vip_limits):
    """Формирует отчёт по заказам."""
    count = 0
    totals = {}
    has_large = False

    # Все показатели по заказам считаем за один проход по генератору
    for user, amount in read_orders(path):
        amount = float(amount)
        count += 1
        totals[user] = totals.get(user, 0.0) + amount

        if amount > 1000:
            has_large = True

    return {
        "orders": count,
        "totals": totals,
        "has_large": has_large,
        "vip_over_limit": vip_over_limit(totals, vip_users, vip_limits),
        "last": last_orders(path, 3),
    }