from contextlib import contextmanager


class InventoryError(Exception):
    """Базовое исключение для ошибок складского учёта."""


class UnknownItemError(InventoryError, LookupError):
    """Товар отсутствует на складе."""

    def __init__(self, sku):
        self.sku = sku
        super().__init__(f"Unknown item: {sku}")


class InsufficientStockError(InventoryError):
    """Недостаточное количество товара на складе."""

    def __init__(self, sku, requested, available):
        self.sku = sku
        self.requested = requested
        self.available = available

        super().__init__(
            f"Insufficient stock for {sku}: "
            f"requested {requested}, available {available}"
        )

    @property
    def shortage(self):
        """Возвращает недостающее количество товара."""
        return self.requested - self.available


class InvalidQuantityError(InventoryError, ValueError):
    """Некорректное количество товара."""


class Inventory:
    """Система учёта остатков товаров на складе."""

    def __init__(self):
        self._stock = {}

    @staticmethod
    def _validate_quantity(qty):
        """Проверяет корректность количества товара."""
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise InvalidQuantityError(f"Invalid quantity: {qty!r}")

    def add(self, sku, qty):
        """Добавляет товар на склад."""
        self._validate_quantity(qty)
        self._stock[sku] = self._stock.get(sku, 0) + qty

    def remove(self, sku, qty):
        """Списывает товар со склада."""
        self._validate_quantity(qty)

        available = self.quantity(sku)

        if qty > available:
            raise InsufficientStockError(sku, qty, available)

        self._stock[sku] -= qty

    def quantity(self, sku):
        """Возвращает текущий остаток товара."""
        try:
            return self._stock[sku]
        except KeyError:
            raise UnknownItemError(sku) from None

    @contextmanager
    def transaction(self):
        """Откатывает изменения, если блок завершился с исключением."""
        snapshot = self._stock.copy()

        try:
            yield self
        except BaseException:
            self._stock = snapshot
            raise

# UnknownItemError наследуется от LookupError, т.к. возникает
# при попытке найти отсутствующий товар. Поэтому
# его можно обрабатывать вместе с другими ошибками поиска.

# InsufficientStockError возникает при обращении к существующему
# товару, количество которого недостаточно для выполнения операции.
# Поэтому наследование от LookupError в данном случае не требуется

if __name__ == "__main__":
    inv = Inventory()
    inv.add("apple", 10)
    inv.add("pear", 3)
    inv.add("apple", 5)
    assert inv.quantity("apple") == 15

    # Проверка некорректного количества при добавлении и списании
    for operation in (inv.add, inv.remove):
        for bad in (0, -1, 2.5, "3", True, False, None):
            try:
                operation("apple", bad)
            except InvalidQuantityError as error:
                assert isinstance(error, ValueError)
                assert isinstance(error, InventoryError)
            else:
                raise AssertionError(f"Допустили количество {bad!r}")

            assert inv.quantity("apple") == 15

    # Проверка отсутствующего товара
    try:
        inv.remove("kiwi", 1)
    except UnknownItemError as error:
        assert isinstance(error, LookupError)
        assert isinstance(error, InventoryError)
        assert error.sku == "kiwi" and "kiwi" in str(error)
        assert error.__suppress_context__ or error.__context__ is None
    else:
        raise AssertionError("Ожидалась ошибка UnknownItemError")

    # Проверка недостаточного остатка
    try:
        inv.remove("pear", 5)
    except InsufficientStockError as error:
        assert error.sku == "pear"
        assert (error.requested, error.available, error.shortage) == (5, 3, 2)
    else:
        raise AssertionError("Ожидалась ошибка InsufficientStockError")

    assert inv.quantity("pear") == 3

    # Успешная транзакция
    with inv.transaction():
        inv.remove("apple", 5)
        inv.add("kiwi", 7)

    assert inv.quantity("apple") == 10
    assert inv.quantity("kiwi") == 7

    # Откат транзакции при ошибке
    try:
        with inv.transaction():
            inv.remove("apple", 4)
            inv.add("plum", 2)
            inv.remove("pear", 100)
    except InsufficientStockError:
        pass
    else:
        raise AssertionError("Транзакция должна передать ошибку наружу")

    assert inv.quantity("apple") == 10
    assert inv.quantity("pear") == 3

    # Проверка удаления товара, добавленного внутри отменённой транзакции
    try:
        inv.quantity("plum")
    except UnknownItemError:
        pass
    else:
        raise AssertionError("После отката на складе остался plum")

    # Откат при KeyboardInterrupt
    try:
        with inv.transaction():
            inv.remove("apple", 1)
            raise KeyboardInterrupt
    except KeyboardInterrupt:
        pass
    else:
        raise AssertionError("Транзакция подавила KeyboardInterrupt")

    assert inv.quantity("apple") == 10

    # Задание 1*. Откат внутренней транзакции
    with inv.transaction():
        inv.remove("apple", 1)

        try:
            with inv.transaction():
                inv.remove("apple", 2)
                inv.remove("pear", 100)
        except InsufficientStockError:
            pass

        assert inv.quantity("apple") == 9

    assert inv.quantity("apple") == 9

    # Задание 1*. Откат внешней транзакции
    try:
        with inv.transaction():
            inv.remove("apple", 1)

            with inv.transaction():
                inv.remove("apple", 1)

            assert inv.quantity("apple") == 7
            raise RuntimeError
    except RuntimeError:
        pass
    else:
        raise AssertionError("Транзакция подавила RuntimeError")

    assert inv.quantity("apple") == 9

    # Дополнительная проверка списания всего остатка
    inv.remove("pear", 3)
    assert inv.quantity("pear") == 0

    # Повторное пополнение после полного списания
    inv.add("pear", 2)
    assert inv.quantity("pear") == 2

    print("Тесты пройдены")