import importlib
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

loader = importlib.import_module("src.data_loader")
problem = importlib.import_module("src.problem_definition")


class ProblemDefinitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dataset = loader.load_dataset(PROJECT_ROOT / "data" / "raw")

    def test_create_periods_uses_five_days_and_four_slots(self) -> None:
        periods = problem.create_periods()

        self.assertEqual(len(periods), 20)
        self.assertEqual(periods[0]["period_id"], "P01")
        self.assertEqual(periods[-1]["period_id"], "P20")
        self.assertEqual({period["day"] for period in periods}, {1, 2, 3, 4, 5})
        self.assertEqual({period["slot"] for period in periods}, {1, 2, 3, 4})

    def test_conflict_matrix_is_symmetric_and_uses_zero_diagonal(self) -> None:
        matrix = problem.build_conflict_matrix(self.dataset)
        exam_sizes = problem.build_exam_sizes(self.dataset)
        exam_ids = sorted(exam_sizes)

        for exam_id in exam_ids:
            self.assertEqual(matrix[exam_id][exam_id], 0)
            self.assertGreater(exam_sizes[exam_id], 0)

        for first_id in exam_ids[:10]:
            for second_id in exam_ids[:10]:
                self.assertEqual(matrix[first_id][second_id], matrix[second_id][first_id])

    def test_exam_summary_keeps_registered_student_counts(self) -> None:
        matrix = problem.build_conflict_matrix(self.dataset)
        exam_sizes = problem.build_exam_sizes(self.dataset)
        summary_rows = problem.build_exam_summary(self.dataset, matrix)
        summary_by_exam_id = {row["exam_id"]: row for row in summary_rows}

        for exam_id, exam_size in exam_sizes.items():
            self.assertEqual(summary_by_exam_id[exam_id]["registered_students"], exam_size)

    def test_student_load_summary_has_one_row_per_student(self) -> None:
        rows = problem.build_student_load_summary(self.dataset)

        self.assertEqual(len(rows), len(self.dataset["students"]))
        self.assertIn("registered_exam_count", rows[0])
        self.assertGreater(rows[0]["registered_exam_count"], 0)


if __name__ == "__main__":
    unittest.main()
