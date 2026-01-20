import csv
import tempfile
import unittest
from pathlib import Path
import sys

SRC_PATH = Path(__file__).resolve().parents[1] / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from habit_tracker import storage  # noqa: E402


class StorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        storage.init_db(str(self.db_path))

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_add_and_list_habits(self) -> None:
        storage.add_habit(str(self.db_path), "Drink Water", "8 glasses")
        habits = storage.list_habits(str(self.db_path))
        self.assertEqual(len(habits), 1)
        self.assertEqual(habits[0]["name"], "Drink Water")
        self.assertEqual(habits[0]["total_logs"], 0)

    def test_log_and_stats(self) -> None:
        storage.add_habit(str(self.db_path), "Read", "10 pages")
        storage.log_habit(str(self.db_path), "Read", "2026-01-20")
        stats = storage.get_stats(str(self.db_path))
        self.assertEqual(stats["total_habits"], 1)
        self.assertEqual(stats["total_logs"], 1)
        self.assertIsNotNone(stats["top_habit"])
        self.assertEqual(stats["top_habit"]["name"], "Read")

    def test_export_csv(self) -> None:
        storage.add_habit(str(self.db_path), "Walk", "30 minutes")
        storage.log_habit(str(self.db_path), "Walk", "2026-01-20")
        output_path = Path(self.temp_dir.name) / "export.csv"
        rows_written = storage.export_csv(str(self.db_path), str(output_path))
        self.assertEqual(rows_written, 1)
        with output_path.open("r", encoding="utf-8") as handle:
            reader = csv.reader(handle)
            rows = list(reader)
        self.assertEqual(rows[0], ["habit_name", "description", "log_date"])
        self.assertEqual(rows[1][0], "Walk")
        self.assertEqual(rows[1][2], "2026-01-20")


if __name__ == "__main__":
    unittest.main()
