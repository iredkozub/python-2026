from contextlib import contextmanager


class EditableText:
    """Текстовый документ с поддержкой вложенных блокировок."""

    def __init__(self, text):
        self.text = text
        self._lock_depth = 0

    def replace(self, old, new):
        """Заменяет все вхождения подстроки, если документ доступен."""
        if self._lock_depth > 0:
            raise RuntimeError("документ заблокирован")

        self.text = self.text.replace(old, new)

    @contextmanager
    def locked(self):
        """Блокирует редактирование на время блока with."""
        self._lock_depth += 1

        try:
            yield self
        finally:
            self._lock_depth -= 1

if __name__ == "__main__":
    doc = EditableText("кот и котенок")
    doc.replace("кот", "пёс")
    assert doc.text == "пёс и пёсенок"

    try:
        with doc.locked() as current:
            assert current is doc
            doc.replace("пёс", "кот")
    except RuntimeError as error:
        assert str(error) == "документ заблокирован"
    else:
        raise AssertionError("Ожидалась блокировка редактирования")

    assert doc.text == "пёс и пёсенок"
    doc.replace("пёс", "кот")
    assert doc.text == "кот и котенок"

    try:
        with doc.locked():
            raise ValueError("Test error")
    except ValueError:
        pass
    else:
        raise AssertionError("Ошибка была подавлена")

    doc.replace("котенок", "щенок")
    assert doc.text == "кот и щенок"

    # Задание 3*
    other = EditableText("cat")

    with doc.locked():
        with doc.locked():
            other.replace("cat", "dog")

        # После выхода из внутреннего блока документ всё ещё заблокирован
        try:
            doc.replace("кот", "пёс")
        except RuntimeError as error:
            assert str(error) == "документ заблокирован"
        else:
            raise AssertionError("Внешняя блокировка снялась слишком рано")

        assert doc.text == "кот и щенок"

    assert other.text == "dog"

    # Проверка полного снятия блокировки
    doc.replace("кот", "пёс")
    assert doc.text == "пёс и щенок"

    print("Тесты пройденф")