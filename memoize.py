from functools import wraps
from time import perf_counter


def memoize(func):
    cache = {}

    @wraps(func)
    def wrapper(*args, **kwargs):
        key = (args, tuple(sorted(kwargs.items())))

        try:
            hash(key)
        except TypeError:
            # Нехешируемые аргументы обрабатываются без кэша.
            return func(*args, **kwargs)

        if key in cache:
            wrapper.hits += 1
            return cache[key]

        wrapper.misses += 1
        result = func(*args, **kwargs)
        cache[key] = result
        return result

    def cache_clear():
        cache.clear()
        wrapper.hits = 0
        wrapper.misses = 0

    wrapper.hits = 0
    wrapper.misses = 0
    wrapper.cache_clear = cache_clear

    return wrapper


if __name__ == "__main__":
    calls = []

    def slow_square(x, power=2):
        """Возводит в степень."""
        calls.append(x)
        return x ** power

    sq = memoize(slow_square)

    assert sq(3) == 9 and sq(3) == 9 and sq(3, power=3) == 27
    assert calls == [3, 3]
    assert (sq.hits, sq.misses) == (1, 2)
    assert sq.__name__ == "slow_square"
    assert sq.__doc__ == "Возводит в степень."

    total = memoize(sum)
    assert total([1, 2, 3]) == 6
    assert total([1, 2, 3]) == 6
    assert (total.hits, total.misses) == (0, 0)

    sq.cache_clear()
    assert (sq.hits, sq.misses) == (0, 0)
    sq(3)
    assert calls[-1] == 3

    print("Все тесты пройдены")

    # Эксперимент с рекурсией.
    def fib(n):
        return n if n < 2 else fib(n - 1) + fib(n - 2)

    # Вариант A: рекурсивные вызовы используют исходную fib.
    fast_fib = memoize(fib)

    start = perf_counter()
    result_a = fast_fib(30)
    time_a = perf_counter() - start

    print(
        f"Вариант A: результат={result_a}, "
        f"misses={fast_fib.misses}, время={time_a:.6f} с"
    )

    # Вариант B: имя fib теперь указывает на обёртку с кэшем.
    fib = memoize(fib)

    start = perf_counter()
    result_b = fib(30)
    time_b = perf_counter() - start

    print(
        f"Вариант B: результат={result_b}, "
        f"misses={fib.misses}, время={time_b:.6f} с"
    )

    assert result_a == result_b == 832040


# Правило LEGB: внутри исходной функции рекурсивный вызов fib()
# ищет имя fib в глобальной области видимости при выполнении
# В варианте A глобальное имя fib указывает на исходную функцию,
# поэтому рекурсивные вызовы обходят кэш
# В варианте B глобальное имя fib переназначено на обёртку memoize.
# Поэтому рекурсивные вызовы используют кэш, ускоряя вычисление
