import csv
import datetime
import os
import tempfile
import unittest

import Database
import security
from bank1 import Bank


class TempDatabase(unittest.TestCase):
    """Every test uses throwaway files, never your real bank.db."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original = Database.DB_FILE, Database.data_file
        Database.DB_FILE = os.path.join(self.temp_dir.name, "users.db")
        Database.data_file = os.path.join(self.temp_dir.name, "bank.db")

    def tearDown(self):
        Database.DB_FILE, Database.data_file = self.original
        self.temp_dir.cleanup()


class LockTests(TempDatabase):
    def test_third_wrong_password_locks_the_user(self):
        self.assertEqual(security.wrong_attempt("u"), 2)
        self.assertEqual(security.wrong_attempt("u"), 1)
        self.assertEqual(security.wrong_attempt("u"), 0)
        self.assertGreater(security.seconds_locked("u"), 0)
        self.assertEqual(security.seconds_locked("other"), 0)


class MoneyTests(TempDatabase):
    def test_insufficient_balance_changes_nothing(self):
        a = Bank("A", 100.0, "1111111111", True)
        b = Bank("B", 0.0, "2222222222", True)
        a.withdraw(b, 500.0, "t")
        self.assertEqual((a.balance, b.balance), (100.0, 0.0))

    def test_closing_moves_the_money(self):
        a = Bank("A", 100.0, "1111111111", True)
        b = Bank("B", 5.0, "2222222222", True)
        a.cla(b, "t")
        self.assertEqual((a.balance, b.balance), (0, 105.0))


class AgeTests(unittest.TestCase):
    def test_full_years_and_bad_dates(self):
        today = datetime.date.today()
        born = datetime.date(today.year - 20, 1, 1)
        self.assertEqual(security.age_from(born.strftime("%d-%m-%Y")), 20)
        self.assertIsNone(security.age_from("31-02-2000"))


class ExportTests(TempDatabase):
    def test_csv_has_header_and_safe_names(self):
        Database.save_rows([("1111111111", "=1+1", 100.0, 1)])
        path = os.path.join(self.temp_dir.name, "out.csv")
        self.assertEqual(Database.export_csv(path), 1)
        with open(path, encoding="utf-8-sig", newline="") as file:
            rows = list(csv.reader(file))
        self.assertEqual(rows[0][0], "Date and time")
        self.assertEqual(rows[1][2], "'=1+1")


if __name__ == "__main__":
    unittest.main()
