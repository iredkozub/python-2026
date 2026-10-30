class LRUCache:
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("Ёмкость кэша должна быть положительной")

        self.capacity = capacity
        self._data = {}

    def get(self, key, default=None):
        if key not in self._data:
            return default

        # Обновляем порядок использования ключа.
        
        value = self._data.pop(key)
        self._data[key] = value
        return value

    def put(self, key, value):
        if key in self._data:
            del self._data[key]

        self._data[key] = value

        if len(self._data) > self.capacity:
            # Удаляем элемент, использованный раньше остальных.
            oldest_key = next(iter(self._data))
            del self._data[oldest_key]

    def __len__(self):
        return len(self._data)


if __name__ == "__main__":
    cache = LRUCache(2)

    cache.put("a", 1)
    cache.put("b", 2)

    assert cache.get("a") == 1

    cache.put("c", 3)

    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3

    cache.put("a", 10)
    cache.put("d", 4)

    assert cache.get("c") is None
    assert cache.get("a") == 10
    assert len(cache) == 2

    print("5*: тесты пройдены")


# Обычный словарь сохраняет порядок вставки элементов
# При обращении к ключу он удаляется и вставляется заново,
# поэтому оказывается в конце словаря
# Это позволяет определять наименее недавно использованный элемент
