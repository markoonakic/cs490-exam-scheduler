from __future__ import annotations

import csv
import importlib
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    PROJECT_ROOT_FOR_IMPORT = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(PROJECT_ROOT_FOR_IMPORT))
    MODULE_PREFIX = "src."
else:
    MODULE_PREFIX = f"{__package__}."

algorithms_module = importlib.import_module(f"{MODULE_PREFIX}algorithms")
data_loader_module = importlib.import_module(f"{MODULE_PREFIX}data_loader")
evaluation_module = importlib.import_module(f"{MODULE_PREFIX}evaluation")
problem_definition_module = importlib.import_module(f"{MODULE_PREFIX}problem_definition")

greedy_schedule = algorithms_module.greedy_schedule
hill_climbing_schedule = algorithms_module.hill_climbing_schedule
simulated_annealing_schedule = algorithms_module.simulated_annealing_schedule
load_dataset = data_loader_module.load_dataset
evaluate_schedule = evaluation_module.evaluate_schedule
timed_call = evaluation_module.timed_call
build_conflict_matrix = problem_definition_module.build_conflict_matrix
build_exam_sizes = problem_definition_module.build_exam_sizes
build_exam_summary = problem_definition_module.build_exam_summary
build_student_load_summary = problem_definition_module.build_student_load_summary
create_periods = problem_definition_module.create_periods
get_exam_lookup = problem_definition_module.get_exam_lookup

Schedule = dict[str, dict[str, Any]]

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

ALGORITHM_RUNNERS = [
    ("greedy", greedy_schedule),
    ("hill_climbing", hill_climbing_schedule),
    ("simulated_annealing", simulated_annealing_schedule),
]


def generate_outputs() -> dict[str, Path]:
    """Generate conflict, summary, schedule, and comparison CSV outputs."""
    dataset = load_dataset(RAW_DATA_DIR)
    periods = create_periods()
    conflict_matrix = build_conflict_matrix(dataset)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_paths: dict[str, Path] = {}
    output_paths["conflict_matrix"] = PROCESSED_DATA_DIR / "conflict_matrix.csv"
    write_conflict_matrix(output_paths["conflict_matrix"], dataset, conflict_matrix)

    output_paths["exam_summary"] = PROCESSED_DATA_DIR / "exam_summary.csv"
    write_rows(output_paths["exam_summary"], build_exam_summary(dataset, conflict_matrix))

    output_paths["student_load_summary"] = PROCESSED_DATA_DIR / "student_load_summary.csv"
    write_rows(output_paths["student_load_summary"], build_student_load_summary(dataset))

    comparison_rows: list[dict[str, Any]] = []
    for algorithm_name, algorithm in ALGORITHM_RUNNERS:
        schedule, runtime_seconds = timed_call(algorithm, dataset, conflict_matrix, periods)
        metrics = evaluate_schedule(schedule, dataset, conflict_matrix, periods, runtime_seconds)
        schedule_path = PROCESSED_DATA_DIR / f"schedule_{algorithm_name}.csv"
        write_schedule(schedule_path, schedule, dataset, algorithm_name)
        output_paths[f"schedule_{algorithm_name}"] = schedule_path

        comparison_row = {"algorithm": algorithm_name}
        comparison_row.update(metrics)
        comparison_rows.append(comparison_row)

    output_paths["algorithm_comparison"] = PROCESSED_DATA_DIR / "algorithm_comparison.csv"
    write_rows(output_paths["algorithm_comparison"], comparison_rows)
    return output_paths


def write_conflict_matrix(path: Path, dataset: dict[str, list[dict[str, Any]]], conflict_matrix: dict[str, dict[str, int]]) -> None:
    exam_ids = [str(exam["exam_id"]) for exam in sorted(dataset["exams"], key=lambda row: str(row["exam_id"]))]
    rows = []
    for exam_id in exam_ids:
        row: dict[str, Any] = {"exam_id": exam_id}
        for other_id in exam_ids:
            row[other_id] = conflict_matrix[exam_id][other_id]
        rows.append(row)
    write_rows(path, rows, fieldnames=["exam_id", *exam_ids])


def write_schedule(path: Path, schedule: Schedule, dataset: dict[str, list[dict[str, Any]]], algorithm_name: str) -> None:
    exam_lookup = get_exam_lookup(dataset)
    exam_sizes = build_exam_sizes(dataset)
    rows: list[dict[str, Any]] = []

    for exam_id in sorted(exam_lookup):
        exam = exam_lookup[exam_id]
        assignment = schedule.get(exam_id, {})
        capacity = assignment.get("capacity", assignment.get("room_capacity", ""))
        rows.append(
            {
                "algorithm": algorithm_name,
                "exam_id": exam_id,
                "course_code": exam["course_code"],
                "course_name": exam["course_name"],
                "registered_students": exam_sizes[exam_id],
                "period_id": assignment.get("period_id", ""),
                "day": assignment.get("day", ""),
                "day_name": assignment.get("day_name", ""),
                "slot": assignment.get("slot", ""),
                "room_id": assignment.get("room_id", ""),
                "room_name": assignment.get("room_name", ""),
                "capacity": capacity,
                "room_capacity": capacity,
            }
        )
    write_rows(path, rows)


def write_rows(path: Path, rows: list[dict[str, Any]], fieldnames: list[str] | None = None) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV file: {path}")

    path.parent.mkdir(parents=True, exist_ok=True)
    selected_fieldnames = fieldnames if fieldnames is not None else list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=selected_fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    output_paths = generate_outputs()
    for name, path in output_paths.items():
        print(f"{name}: {path.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
