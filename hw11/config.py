class ConfigError(Exception):
    """Базовая ошибка загрузки конфигурации."""


class ConfigNotFoundError(ConfigError, FileNotFoundError):
    """Файл конфигурации не найден."""

    def __init__(self, path):
        super().__init__(f"Configuration file not found: {path}")


class ConfigSyntaxError(ConfigError):
    """Ошибка синтаксиса в строке файла."""

    def __init__(self, lineno, line):
        self.lineno = lineno
        self.line = line
        super().__init__(f"Invalid syntax at line {lineno}: {line!r}")


class MissingKeyError(ConfigError):
    """В файле отсутствует обязательный ключ."""

    def __init__(self, key):
        self.key = key
        super().__init__(f"Missing key: {key}")


class InvalidValueError(ConfigError, ValueError):
    """Значение не удалось привести к типу из схемы."""

    def __init__(self, key, value, expected):
        self.key = key
        self.value = value
        self.expected = expected

        super().__init__(
            f"Invalid value for {key}: {value!r}, "
            f"expected {expected.__name__}"
        )

def _convert_value(key, value, expected):
    """Преобразует строковое значение в тип, указанный в схеме."""
    try:
        if expected is bool:
            text = value.strip().lower()

            if text in ("true", "yes", "1"):
                return True

            if text in ("false", "no", "0"):
                return False

            raise ValueError(f"Invalid boolean: {value!r}")

        return expected(value)

    except (ValueError, TypeError) as error:
        raise InvalidValueError(key, value, expected) from error

def _read_config(path, strict):
    """Читает строки файла и проверяет синтаксис."""
    raw = {}
    errors = []

    try:
        with open(path, encoding="utf-8") as file:
            for lineno, line in enumerate(file, start=1):
                line = line.strip()

                # Пропускаем пустые строки и комментарии
                if not line or line.startswith("#"):
                    continue

                key, separator, value = line.partition("=")
                key = key.strip()

                # Проверяем наличие разделителя и имени параметра
                if not separator or not key:
                    error = ConfigSyntaxError(lineno, line)

                    if strict:
                        raise error

                    errors.append(error)
                    continue

                raw[key] = value.strip()

    except FileNotFoundError as error:
        raise ConfigNotFoundError(path) from error

    return raw, errors

def load_config(path, schema, strict=True):
    """Загружает настройки и преобразует значения по схеме."""
    try:
        raw, errors = _read_config(path, strict)

    except ConfigNotFoundError as error:
        if strict:
            raise

        raise ExceptionGroup("Configuration errors", [error]) from None

    result = {}

    # Проверяем параметры в порядке их объявления в схеме
    for key, expected in schema.items():
        try:
            if key not in raw:
                raise MissingKeyError(key)

            result[key] = _convert_value(key, raw[key], expected)

        except (MissingKeyError, InvalidValueError) as error:
            if strict:
                raise

            errors.append(error)

    # Возвращаем все обнаруженные ошибки одной группой
    if errors:
        raise ExceptionGroup("Configuration errors", errors)

    return result


if __name__ == "__main__":
    from pathlib import Path
    from tempfile import TemporaryDirectory

    SCHEMA = {
        "host": str,
        "port": int,
        "debug": bool,
        "timeout": float,
    }

    with TemporaryDirectory() as folder:
        path = Path(folder) / "settings.cfg"

        # Проверка отсутствующего файла
        try:
            load_config(path, SCHEMA)
        except ConfigNotFoundError as error:
            assert isinstance(error, FileNotFoundError)
            assert isinstance(error, ConfigError)
            assert isinstance(error.__cause__, FileNotFoundError)
            assert str(path) in str(error)
        else:
            raise AssertionError("Ожидалась ошибка ConfigNotFoundError")

        # Проверка корректной конфигурации и лишнего ключа
        path.write_text(
            "# сервер\nhost = localhost\nport = 8080\n\n"
            "debug = yes\ntimeout = 2.5\nextra = ignored\n",
            encoding="utf-8",
        )

        expected = {
            "host": "localhost",
            "port": 8080,
            "debug": True,
            "timeout": 2.5,
        }

        assert load_config(path, SCHEMA) == expected
        assert load_config(path, SCHEMA, strict=False) == expected

        # Проверка приоритета синтаксической ошибки
        path.write_text(
            "host = localhost\nport = eighty\n"
            "это не строка конфига\ndebug = maybe\n",
            encoding="utf-8",
        )

        try:
            load_config(path, SCHEMA)
        except ConfigSyntaxError as error:
            assert error.lineno == 3
            assert error.line == "это не строка конфига"
        else:
            raise AssertionError("Ожидалась ошибка ConfigSyntaxError")

        # Задание 2*. Проверка группировки исключений
        caught = []

        try:
            load_config(path, SCHEMA, strict=False)
        except* ConfigSyntaxError as group:
            caught.extend(("syntax", e.lineno) for e in group.exceptions)
        except* InvalidValueError as group:
            caught.extend(("value", e.key) for e in group.exceptions)
        except* MissingKeyError as group:
            caught.extend(("missing", e.key) for e in group.exceptions)

        assert sorted(caught) == [
            ("missing", "timeout"),
            ("syntax", 3),
            ("value", "debug"),
            ("value", "port"),
        ]

        # Проверка ошибки преобразования типа
        path.write_text(
            "host = localhost\nport = eighty\ndebug = no\n",
            encoding="utf-8",
        )

        try:
            load_config(path, SCHEMA)
        except InvalidValueError as error:
            assert (error.key, error.value, error.expected) == (
                "port", "eighty", int
            )
            assert isinstance(error, ValueError)
            assert isinstance(error.__cause__, ValueError)
        else:
            raise AssertionError("Ожидалась ошибка InvalidValueError")

        # Проверка отсутствующего обязательного ключа
        path.write_text(
            "host = localhost\nport = 80\ndebug = no\n",
            encoding="utf-8",
        )

        try:
            load_config(path, SCHEMA)
        except MissingKeyError as error:
            assert error.key == "timeout"
        else:
            raise AssertionError("Ожидалась ошибка MissingKeyError")

        # Дополнительная проверка логических значений
        for text in ("true", "YES", "1", "false", "No", "0"):
            path.write_text(f"debug = {text}", encoding="utf-8")
            result = load_config(path, {"debug": bool})
            assert result["debug"] is (text in ("true", "YES", "1"))

        # Дополнительная проверка пустого ключа
        path.write_text("  = 123  ", encoding="utf-8")

        try:
            load_config(path, SCHEMA)
        except ConfigSyntaxError as error:
            assert (error.lineno, error.line) == (1, "= 123")
        else:
            raise AssertionError("Ожидалась ошибка для пустого ключа")

    print("Тесты пройдены")


# 1. Почему для ConfigNotFoundError используется from e?
#
# Конструкция raise ... from e сохраняет исходное исключение
# в атрибуте __cause__. Это позволяет установить первоначальную
# причину ошибки и упрощает диагностику проблемы.
# Конструкция from None скрыла бы контекст исходной ошибки
# при выводе traceback

# 2. Особенности наследования от FileNotFoundError.
#
# FileNotFoundError наследуется от OSError, который имеет
# специальный формат строкового представления исключений.
# Например, при передаче номера ошибки, сообщения и имени файла
# результат str(e) выглядит следующим образом:
# [Errno 2] File not found: 'nope.cfg'
#
# Для получения понятного сообщения в конструктор родительского
# класса передается одна заранее сформированная строка,
# содержащая описание ошибки и путь к файлу.
# Результат: Configuration file not found: nope.cfg