import csv
import importlib
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

schedule_generator = importlib.import_module("src.schedule_generator")


class ScheduleGeneratorOutputTests(unittest.TestCase):
    def test_processed_schedule_files_include_algorithm_and_capacity_columns(self) -> None:
        for algorithm_name, _runner in schedule_generator.ALGORITHM_RUNNERS:
            path = PROJECT_ROOT / "data" / "processed" / f"schedule_{algorithm_name}.csv"

            with path.open("r", encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                fieldnames = reader.fieldnames
                if fieldnames is None:
                    self.fail(f"Missing CSV header in {path}")
                self.assertIn("algorithm", fieldnames)
                self.assertIn("capacity", fieldnames)
                row = next(reader)

            self.assertEqual(row["algorithm"], algorithm_name)
            self.assertTrue(row["capacity"])


if __name__ == "__main__":
    unittest.main()
