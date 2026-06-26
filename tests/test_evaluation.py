import importlib
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

problem = importlib.import_module("src.problem_definition")
evaluation = importlib.import_module("src.evaluation")


def build_small_dataset() -> dict[str, list[dict[str, object]]]:
    return {
        "exams": [
            {"exam_id": "E1", "course_code": "C1", "course_name": "One", "study_year": 1, "semester": 1, "exam_duration_minutes": 90},
            {"exam_id": "E2", "course_code": "C2", "course_name": "Two", "study_year": 1, "semester": 1, "exam_duration_minutes": 90},
            {"exam_id": "E3", "course_code": "C3", "course_name": "Three", "study_year": 1, "semester": 1, "exam_duration_minutes": 90},
        ],
        "students": [
            {"student_id": "S1", "index_number": "2025/001", "study_year": 1, "enrollment_year": 2025},
            {"student_id": "S2", "index_number": "2025/002", "study_year": 1, "enrollment_year": 2025},
            {"student_id": "S3", "index_number": "2025/003", "study_year": 1, "enrollment_year": 2025},
        ],
        "registrations": [
            {"registration_id": "R1", "student_id": "S1", "exam_id": "E1", "attempt_no": 1},
            {"registration_id": "R2", "student_id": "S1", "exam_id": "E2", "attempt_no": 1},
            {"registration_id": "R3", "student_id": "S2", "exam_id": "E3", "attempt_no": 1},
            {"registration_id": "R4", "student_id": "S3", "exam_id": "E3", "attempt_no": 1},
        ],
        "rooms": [
            {"room_id": "RM1", "room_name": "Small", "capacity": 1, "has_computers": False},
            {"room_id": "RM2", "room_name": "Large", "capacity": 5, "has_computers": False},
        ],
    }


def assignment(period: dict[str, object], room_id: str) -> dict[str, object]:
    return {
        "period_id": period["period_id"],
        "day": period["day"],
        "day_name": period["day_name"],
        "slot": period["slot"],
        "period_index": period["period_index"],
        "room_id": room_id,
    }


class EvaluationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.dataset = build_small_dataset()
        self.periods = problem.create_periods()
        self.matrix = problem.build_conflict_matrix(self.dataset)

    def test_evaluate_schedule_counts_hard_constraint_violations(self) -> None:
        schedule = {
            "E1": assignment(self.periods[0], "RM1"),
            "E2": assignment(self.periods[0], "RM1"),
            "E3": assignment(self.periods[1], "RM1"),
        }

        metrics = evaluation.evaluate_schedule(schedule, self.dataset, self.matrix, self.periods)

        self.assertEqual(metrics["scheduled_exam_count"], 3)
        self.assertEqual(metrics["missing_exam_count"], 0)
        self.assertEqual(metrics["student_conflicts"], 1)
        self.assertEqual(metrics["room_conflicts"], 1)
        self.assertEqual(metrics["capacity_violations"], 1)
        self.assertEqual(metrics["invalid_period_count"], 0)
        self.assertEqual(metrics["invalid_room_count"], 0)
        self.assertIn("back_to_back_penalty", metrics)
        self.assertIn("average_room_utilization", metrics)
        self.assertGreaterEqual(metrics["total_cost"], 3_000_000)

    def test_invalid_period_and_room_are_hard_violations_without_crash(self) -> None:
        schedule = {
            "E1": {**assignment(self.periods[0], "RM1"), "period_id": "P99"},
            "E2": {**assignment(self.periods[1], "RM2"), "room_id": "RM99"},
            "E3": assignment(self.periods[2], "RM2"),
        }

        metrics = evaluation.evaluate_schedule(schedule, self.dataset, self.matrix, self.periods)

        self.assertEqual(metrics["invalid_period_count"], 1)
        self.assertEqual(metrics["invalid_room_count"], 1)
        self.assertGreaterEqual(metrics["total_cost"], 2_000_000)
        self.assertFalse(evaluation.is_feasible_schedule(schedule, self.dataset, self.matrix, self.periods))

    def test_back_to_back_penalty_and_room_utilization_are_reported(self) -> None:
        schedule = {
            "E1": assignment(self.periods[0], "RM1"),
            "E2": assignment(self.periods[1], "RM2"),
            "E3": assignment(self.periods[2], "RM2"),
        }

        metrics = evaluation.evaluate_schedule(schedule, self.dataset, self.matrix, self.periods)

        self.assertEqual(metrics["back_to_back_penalty"], 5)
        self.assertAlmostEqual(metrics["average_room_utilization"], 0.533333)

    def test_is_feasible_schedule_accepts_valid_schedule(self) -> None:
        schedule = {
            "E1": assignment(self.periods[0], "RM1"),
            "E2": assignment(self.periods[2], "RM1"),
            "E3": assignment(self.periods[0], "RM2"),
        }

        self.assertTrue(evaluation.is_feasible_schedule(schedule, self.dataset, self.matrix, self.periods))

    def test_missing_exam_is_reported(self) -> None:
        schedule = {"E1": assignment(self.periods[0], "RM1")}

        metrics = evaluation.evaluate_schedule(schedule, self.dataset, self.matrix, self.periods)

        self.assertEqual(metrics["missing_exam_count"], 2)
        self.assertEqual(metrics["scheduled_exam_count"], 1)


if __name__ == "__main__":
    unittest.main()
