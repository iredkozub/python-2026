"""Проверки шести ошибок из ревью модуля отчётов."""

import importlib
import sys
import tracemalloc
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


# При запуске без аргументов проверяем исправленный модуль.
module_name = "report_fixed"
if __name__ == "__main__" and len(sys.argv) > 1:
    module_name = sys.argv[1]
module = importlib.import_module(module_name)


class TestReport(unittest.TestCase):
    def setUp(self):
        """Создаём отдельную временную папку для каждого теста."""
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "orders.txt"

    def test_1_read_orders(self):
        """Файл должен оставаться открытым во время обхода генератора."""
        self.path.write_text("anna,100\n\nbob,50\n", encoding="utf-8")
        rows = list(module.read_orders(self.path))
        self.assertEqual(rows, [["anna", "100"], ["bob", "50"]])

    def test_2_totals_by_user(self):
        """Заказы одного клиента могут идти вразнобой."""
        orders = [("anna", "100"), ("bob", "50"), ("anna", "700")]
        totals = module.totals_by_user(orders)
        self.assertEqual(totals, {"anna": 800.0, "bob": 50.0})

    def test_3_has_large_orders(self):
        """Порог должен быть превышен строго."""
        orders = [("anna", "100"), ("bob", "500")]
        self.assertFalse(module.has_large_orders(orders))
        self.assertFalse(module.has_large_orders(orders, threshold=500))
        self.assertTrue(module.has_large_orders(orders, threshold=499))

    def test_4_vip_over_limit(self):
        """Отсутствие лимита у Кейт должно вызвать предупреждение."""
        totals = {"anna": 800.0, "bob": 80.0, "kate": 300.0}
        users = ["anna", "bob", "kate"]
        with self.assertWarnsRegex(UserWarning, "kate"):
            result = module.vip_over_limit(totals, users, [500, 10])
        self.assertEqual(result, ["anna", "bob"])

    def test_5_last_orders(self):
        """Для двух последних строк не нужно хранить весь файл в памяти."""
        with self.path.open("w", encoding="utf-8") as file:
            for _ in range(100_000):
                file.write("anna,100\n")
            file.write("kate,300\nbob,30\n")

        # Измеряем только чтение. Размер файла служит верхней границей
        # для пика выделенной памяти в этом тестовом примере.
        tracemalloc.start()
        try:
            last = module.last_orders(self.path, 2)
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()

        self.assertEqual(last, ["kate,300", "bob,30"])
        self.assertLess(peak, self.path.stat().st_size)

    def test_6_build_report(self):
        """После подсчёта заказов суммы по клиентам должны сохраниться."""
        self.path.write_text("anna,100\nbob,50\n", encoding="utf-8")

        # Подменяем чтение, чтобы ошибка закрытого файла из теста 1
        # не мешала проверить повторный обход одного итератора.
        def read_sample(path):
            return iter([("anna", "100"), ("bob", "50")])

        with patch.object(module, "read_orders", read_sample):
            report = module.build_report(self.path, [], [])

        self.assertEqual(report["orders"], 2)
        self.assertEqual(report["totals"], {"anna": 100.0, "bob": 50.0})
        self.assertFalse(report["has_large"])


if __name__ == "__main__":
    # Имя модуля уже обработано, передавать его в unittest не нужно.
    unittest.main(argv=[sys.argv[0]], verbosity=2)
