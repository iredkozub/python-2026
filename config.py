class Config:
    def __init__(self, data):
        if not isinstance(data, dict):
            raise TypeError("Ожидается словарь")

        object.__setattr__(self, "_data", data)

    def __getattr__(self, name):
        data = object.__getattribute__(self, "_data")

        if name not in data:
            raise AttributeError(name)

        value = data[name]

        if isinstance(value, dict):
            return Config(value)

        return value

    def __setattr__(self, name, value):
        if name == "_data":
            raise AttributeError("Нельзя заменять внутренний словарь")

        data = object.__getattribute__(self, "_data")

        if isinstance(value, Config):
            value = value.to_dict()

        data[name] = value

    def __dir__(self):
        data = object.__getattribute__(self, "_data")
        return sorted(set(super().__dir__()) | set(data.keys()))

    def to_dict(self):
        return object.__getattribute__(self, "_data")


if __name__ == "__main__":
    raw = {
        "db": {
            "host": "localhost",
            "port": 5432
        },
        "debug": True
    }

    cfg = Config(raw)

    assert cfg.debug is True
    assert cfg.db.host == "localhost"
    assert cfg.db.port == 5432

    assert getattr(cfg, "timeout", 30) == 30
    assert hasattr(cfg.db, "user") is False

    cfg.db.port = 6543
    assert raw["db"]["port"] == 6543

    cfg.timeout = 10
    assert raw["timeout"] == 10

    assert cfg.to_dict() is raw
    assert "db" in dir(cfg)

    try:
        cfg.unknown
        assert False, "Ожидали AttributeError"
    except AttributeError:
        pass

    print("6*: тесты пройдены")


# При отсутствии атрибута нужно выбрасывать AttributeError,
# потому что hasattr() и getattr(...., default) работают через него
# 
# 
# object.__setattr__ и object.__getattribute__ используются,
# чтобы не вызвать рекурсию внутри переопределённых методов