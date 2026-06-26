import importlib
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

generate_dataset = importlib.import_module("src.generate_dataset")


class BuildDatasetTests(unittest.TestCase):
    def test_build_dataset_returns_required_sizes_and_unique_identifiers(self) -> None:
        dataset = generate_dataset.build_dataset(student_count=180, seed=42)

        exams = dataset["exams"]
        students = dataset["students"]
        rooms = dataset["rooms"]

        self.assertEqual(len(exams), 50)
        self.assertEqual(len(students), 180)
        self.assertEqual(len(rooms), 10)

        self.assertEqual(len({exam["exam_id"] for exam in exams}), 50)
        self.assertEqual(len({student["student_id"] for student in students}), 180)
        self.assertEqual(len({room["room_id"] for room in rooms}), 10)

    def test_registrations_reference_existing_entities_and_cover_all_exams(self) -> None:
        dataset = generate_dataset.build_dataset(student_count=180, seed=42)

        exam_ids = {exam["exam_id"] for exam in dataset["exams"]}
        student_ids = {student["student_id"] for student in dataset["students"]}
        registrations = dataset["registrations"]

        pairs = {(row["student_id"], row["exam_id"]) for row in registrations}
        registered_exam_ids = {row["exam_id"] for row in registrations}

        self.assertEqual(len(pairs), len(registrations))
        self.assertTrue(all(row["exam_id"] in exam_ids for row in registrations))
        self.assertTrue(all(row["student_id"] in student_ids for row in registrations))
        self.assertEqual(registered_exam_ids, exam_ids)

    def test_write_dataset_creates_expected_csv_files(self) -> None:
        dataset = generate_dataset.build_dataset(student_count=180, seed=42)

        with tempfile.TemporaryDirectory() as temp_dir:
            output_paths = generate_dataset.write_dataset(Path(temp_dir), dataset)

            expected_names = {
                "exams.csv",
                "students.csv",
                "student_exam_registrations.csv",
                "rooms.csv",
            }

            self.assertEqual({path.name for path in output_paths.values()}, expected_names)
            self.assertTrue(all(path.exists() for path in output_paths.values()))


if __name__ == "__main__":
    unittest.main()
