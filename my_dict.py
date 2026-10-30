class MyDict:
    def __init__(self, size=8):
        self._buckets = [[] for _ in range(size)]
        self._len = 0
        self._order = [] # 1*

    def _index(self, key):
        return hash(key) % len(self._buckets)

    def __setitem__(self, key, value):
        bucket = self._buckets[self._index(key)]

        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[i] = (key, value)
                return

        bucket.append((key, value))
        self._len += 1
        self._order.append(key) # 1*

        if self._len > len(self._buckets) * 2 / 3:
            self._resize()

    def _resize(self):
        old_buckets = self._buckets
        self._buckets = [[] for _ in range(len(old_buckets) * 2)]

        for bucket in old_buckets:
            for key, value in bucket:
                self._buckets[self._index(key)].append((key, value))

    def __getitem__(self, key):
        bucket = self._buckets[self._index(key)]

        for existing_key, value in bucket:
            if existing_key == key:
                return value

        raise KeyError(key)

    def __delitem__(self, key):
        bucket = self._buckets[self._index(key)]

        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                del bucket[i]
                self._len -= 1
                for position, saved_key in enumerate(self._order): # 1*
                    if saved_key == key:
                        del self._order[position]
                        break
                return

        raise KeyError(key)

    def __contains__(self, key):
        bucket = self._buckets[self._index(key)]
        return any(existing_key == key for existing_key, _ in bucket)

    def __len__(self):
        return self._len

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def stats(self):
        return (
            len(self._buckets),
            self._len,
            max(len(bucket) for bucket in self._buckets)
        )

    def __repr__(self):
        pairs = []

        for bucket in self._buckets:
            for key, value in bucket:
                pairs.append(f"{key!r}: {value!r}")

        return "MyDict({" + ", ".join(pairs) + "})"
    
    # 1*: обход элементов в порядке вставки

    def keys(self):
        return iter(self._order)

    def values(self):
        for key in self._order:
            yield self[key]

    def items(self):
        for key in self._order:
            yield key, self[key]

    def __iter__(self):
        return self.keys()

if __name__ == "__main__":
    import time

    d = MyDict()

    for i in range(1000):
        d[f"key{i}"] = i

    assert len(d) == 1000
    assert d["key42"] == 42
    assert "key7" in d and "nope" not in d

    d["key42"] = -1
    assert d["key42"] == -1
    assert len(d) == 1000

    del d["key42"]
    assert "key42" not in d
    assert len(d) == 999

    assert d.get("nope") is None
    assert d.get("nope", 0) == 0

    for action in (
        lambda: d["nope"],
        lambda: d.__delitem__("nope")
    ):
        try:
            action()
            assert False, "Ожидали KeyError"
        except KeyError:
            pass

    buckets, size, longest = d.stats()
    assert size == 999
    assert size <= buckets * 2 / 3

    print("Обычные ключи:", d.stats())

    class BadHash:
        def __init__(self, value):
            self.value = value

        def __hash__(self):
            return 42

        def __eq__(self, other):
            if not isinstance(other, BadHash):
                return NotImplemented
            return self.value == other.value

    start = time.perf_counter()
    normal = MyDict()

    for i in range(1000):
        normal[f"item{i}"] = i

    normal_time = time.perf_counter() - start

    start = time.perf_counter()
    collisions = MyDict()

    for i in range(1000):
        collisions[BadHash(i)] = i

    collision_time = time.perf_counter() - start

    assert len(collisions) == 1000

    print("Коллизии:", collisions.stats())
    print(f"Обычные ключи: {normal_time:.6f} с")
    print(f"Одинаковые хеши: {collision_time:.6f} с")
    
    # Тесты 1*

    ordered = MyDict(size=2)

    ordered["first"] = 10
    ordered["second"] = 20
    ordered["third"] = 30
    ordered["second"] = 99

    assert list(ordered) == ["first", "second", "third"]
    assert list(ordered.values()) == [10, 99, 30]

    del ordered["second"]
    ordered["second"] = 50

    assert list(ordered.items()) == [
        ("first", 10),
        ("third", 30),
        ("second", 50)
    ]

    print("Дополнительное задание 1*: тесты пройдены")

# При увеличении таблицы меняется количество корзин, поэтому
# результат hash(key) % len(self._buckets) тоже может измениться.
# По этой причине все пары необходимо распределять заново.

# Для 1000 строковых ключей элементы обычно распределяются по
# разным корзинам. Если все ключи имеют хеш 42, они попадут
# в одну корзину, увеличив её длину до 1000
# В таком случае поиск и вставка становятся медленнее