
class Money:
    __slots__ = ("amount", "currency")

    def __init__(self, amount, currency):
        if not isinstance(amount, int):
            raise TypeError("Сумма должна быть целым числом")

        if not isinstance(currency, str):
            raise TypeError("Валюта должна быть строкой")

        object.__setattr__(self, "amount", amount)
        object.__setattr__(self, "currency", currency)

    def __setattr__(self, name, value):
        raise AttributeError("Объект Money нельзя изменять")

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented

        return (
            self.amount == other.amount
            and self.currency == other.currency
        )

    def __hash__(self):
        return hash((self.amount, self.currency))

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented

        if self.currency != other.currency:
            raise ValueError("Нельзя складывать разные валюты")

        return Money(self.amount + other.amount, self.currency)

    def __repr__(self):
        return f"Money({self.amount}, {self.currency!r})"


def total_by_currency(payments):
    totals = {}

    for payment in payments:
        currency = payment.currency

        if currency not in totals:
            totals[currency] = Money(0, currency)

        totals[currency] = totals[currency] + payment

    return totals


if __name__ == "__main__":
    assert len({
        Money(100, "RUB"),
        Money(100, "RUB"),
        Money(100, "USD")
    }) == 2

    prices = {Money(100, "RUB"): "сто рублей"}
    assert prices[Money(100, "RUB")] == "сто рублей"

    assert Money(100, "RUB") + Money(50, "RUB") == Money(150, "RUB")
    assert repr(Money(1500, "RUB")) == "Money(1500, 'RUB')"

    for action in (
        lambda m: setattr(m, "amount", 5),
        lambda m: setattr(m, "extra", 1)
    ):
        try:
            action(Money(1, "RUB"))
            assert False, "Ожидали AttributeError"
        except AttributeError:
            pass

    try:
        Money(1, "RUB") + Money(1, "USD")
        assert False, "Ожидали ValueError"
    except ValueError:
        pass

    pays = [
        Money(100, "RUB"),
        Money(5, "USD"),
        Money(250, "RUB")
    ]

    assert total_by_currency(pays) == {
        "RUB": Money(350, "RUB"),
        "USD": Money(5, "USD")
    }

    print("Все тесты пройдены")
    print(total_by_currency(pays))


# Если изменить поля объекта после добавления в множество или словарь,
# его хеш может измениться, и поиск перестанет работать правильно
# Аналогичная проблема возникает в примере с Point из лекции:
# изменение координат нарушает согласованность хеша и равенства
# Поэтому поля Money запрещено изменять после создания объекта
