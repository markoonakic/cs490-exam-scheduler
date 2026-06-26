import importlib
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

loader = importlib.import_module("src.data_loader")
problem = importlib.import_module("src.problem_definition")
evaluation = importlib.import_module("src.evaluation")
algorithms = importlib.import_module("src.algorithms")


class AlgorithmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dataset = loader.load_dataset(PROJECT_ROOT / "data" / "raw")
        cls.periods = problem.create_periods()
        cls.matrix = problem.build_conflict_matrix(cls.dataset)

    def assert_feasible_complete_schedule(self, schedule: dict[str, dict[str, object]]) -> None:
        metrics = evaluation.evaluate_schedule(schedule, self.dataset, self.matrix, self.periods)
        self.assertEqual(metrics["scheduled_exam_count"], len(self.dataset["exams"]))
        self.assertEqual(metrics["missing_exam_count"], 0)
        self.assertEqual(metrics["student_conflicts"], 0)
        self.assertEqual(metrics["room_conflicts"], 0)
        self.assertEqual(metrics["capacity_violations"], 0)

    def test_greedy_schedule_is_complete_feasible_and_deterministic(self) -> None:
        first_schedule = algorithms.greedy_schedule(self.dataset, self.matrix, self.periods)
        second_schedule = algorithms.greedy_schedule(self.dataset, self.matrix, self.periods)

        self.assertEqual(first_schedule, second_schedule)
        self.assert_feasible_complete_schedule(first_schedule)

    def test_hill_climbing_keeps_feasible_schedule_and_does_not_worsen_cost(self) -> None:
        greedy = algorithms.greedy_schedule(self.dataset, self.matrix, self.periods)
        improved = algorithms.hill_climbing_schedule(self.dataset, self.matrix, self.periods, seed=42, max_passes=3)

        greedy_cost = evaluation.calculate_cost(greedy, self.dataset, self.matrix, self.periods)
        improved_cost = evaluation.calculate_cost(improved, self.dataset, self.matrix, self.periods)

        self.assert_feasible_complete_schedule(improved)
        self.assertLessEqual(improved_cost, greedy_cost)

    def test_simulated_annealing_keeps_feasible_schedule_and_is_deterministic(self) -> None:
        first_schedule = algorithms.simulated_annealing_schedule(
            self.dataset, self.matrix, self.periods, seed=42, max_iterations=200
        )
        second_schedule = algorithms.simulated_annealing_schedule(
            self.dataset, self.matrix, self.periods, seed=42, max_iterations=200
        )

        self.assertEqual(first_schedule, second_schedule)
        self.assert_feasible_complete_schedule(first_schedule)


if __name__ == "__main__":
    unittest.main()
