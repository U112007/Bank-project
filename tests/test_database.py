import os
import sqlite3
import tempfile
import unittest

import Database


class SaveRowsTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_file = Database.DB_FILE
        self.original_data_file = Database.data_file
        Database.DB_FILE = os.path.join(self.temp_dir.name, "users.db")
        Database.data_file = os.path.join(self.temp_dir.name, "bank.db")

    def tearDown(self):
        Database.DB_FILE = self.original_db_file
        Database.data_file = self.original_data_file
        self.temp_dir.cleanup()

    def test_failed_save_rolls_back_account_and_transaction_changes(self):
        original_accounts = [("123", "Example", 100.0, 1)]
        Database.save_rows(original_accounts)
        original_transactions = Database.load_transactions()

        with self.assertRaises(sqlite3.IntegrityError):
            Database.save_rows([
                ("123", "Example", 80.0, 1),
                ("456", None, 25.0, 1),
            ])

        self.assertEqual(Database.load_rows(), original_accounts)
        self.assertEqual(Database.load_transactions(), original_transactions)


if __name__ == "__main__":
    unittest.main()
