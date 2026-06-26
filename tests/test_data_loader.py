import importlib
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

data_loader = importlib.import_module("src.data_loader")
load_dataset = data_loader.load_dataset


class DataLoaderTests(unittest.TestCase):
    def test_load_dataset_uses_raw_schema_and_parses_types(self) -> None:
        dataset = load_dataset(PROJECT_ROOT / "data" / "raw")

        self.assertEqual(len(dataset["exams"]), 50)
        self.assertEqual(len(dataset["rooms"]), 10)
        self.assertIsInstance(dataset["exams"][0]["study_year"], int)
        self.assertIsInstance(dataset["exams"][0]["exam_duration_minutes"], int)
        self.assertIsInstance(dataset["rooms"][0]["capacity"], int)
        self.assertIsInstance(dataset["rooms"][0]["has_computers"], bool)

    def test_load_dataset_rejects_unknown_directory(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_dataset(PROJECT_ROOT / "data" / "missing_raw")

    def test_validate_dataset_rejects_non_positive_room_capacity(self) -> None:
        dataset = {
            "exams": [{"exam_id": "E1"}],
            "students": [{"student_id": "S1"}],
            "registrations": [],
            "rooms": [{"room_id": "RM0", "capacity": 0}],
        }

        with self.assertRaisesRegex(ValueError, "capacity"):
            data_loader.validate_dataset(dataset)


if __name__ == "__main__":
    unittest.main()
