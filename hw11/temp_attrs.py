from contextlib import contextmanager, suppress
from inspect import getattr_static, isdatadescriptor


@contextmanager
def temporary_attrs(obj, **changes):
    """Временно изменяет атрибуты объекта и восстанавливает их после блока."""
    missing = object()
    saved = []

    try:
        for name, value in changes.items():
            # Учитываем атрибуты, которые хранятся в слотах
            descriptor = getattr_static(type(obj), name, None)

            if isdatadescriptor(descriptor):
                old_value = getattr(obj, name, missing)
            else:
                namespace = getattr(obj, "__dict__", {})
                old_value = namespace.get(name, missing)

            setattr(obj, name, value)
            saved.append((name, old_value))

        yield obj

    finally:
        # Отменяем успешные изменения в обратном порядке
        for name, old_value in reversed(saved):
            if old_value is missing:
                with suppress(AttributeError):
                    delattr(obj, name)
            else:
                setattr(obj, name, old_value)

# Блок try/finally гарантирует запуск восстановления атрибутов
# как при нормальном завершении блока with, так и при исключении.
# Он также позволяет отменить уже выполненные изменения, если
# установка одного из следующих атрибутов завершилась ошибкой

# Простого сохранения значения через getattr недостаточно,
# поскольку атрибут может принадлежать классу, а не экземпляру.
# Если восстановить его через setattr, у экземпляра появится
# собственный атрибут, который будет затенять атрибут класса.
# Поэтому временно созданные атрибуты экземпляра необходимо удалять


if __name__ == "__main__":
    import math

    class Settings:
        debug = False

        def __init__(self):
            self.timeout = 10

    s = Settings()

    # Проверка временного изменения атрибутов
    with temporary_attrs(s, timeout=1, debug=True, region="eu") as current:
        assert current is s
        assert s.timeout == 1
        assert s.debug is True
        assert s.region == "eu"

    # Проверка восстановления исходного состояния
    assert s.timeout == 10
    assert s.debug is False
    assert "debug" not in vars(s)
    assert not hasattr(s, "region")

    # Проверка восстановления после исключения
    try:
        with temporary_attrs(s, timeout=0):
            raise RuntimeError("Test error")
    except RuntimeError:
        pass
    else:
        raise AssertionError("Исключение было подавлено")

    assert s.timeout == 10

    # Проверка частичного изменения атрибутов при использовании __slots__
    class Slotted:
        __slots__ = ("a",)

        def __init__(self):
            self.a = 1

    sl = Slotted()

    try:
        with temporary_attrs(sl, a=2, b=3):
            raise AssertionError("Тело блока не должно выполняться")
    except AttributeError:
        pass

    assert sl.a == 1

    # Проверка временной подмены атрибута модуля
    original_pi = math.pi

    with temporary_attrs(math, pi=3):
        assert math.pi == 3

    assert math.pi == original_pi

    # Дополнительная проверка атрибута со значением None
    s.region = None

    with temporary_attrs(s, region="eu"):
        assert s.region == "eu"

    assert s.region is None

    # Дополнительная проверка вложенных контекстных менеджеров
    with temporary_attrs(s, timeout=5):
        with temporary_attrs(s, timeout=1):
            assert s.timeout == 1

        assert s.timeout == 5

    assert s.timeout == 10

    print("Тесты пройдены")