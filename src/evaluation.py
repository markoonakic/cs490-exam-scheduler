from __future__ import annotations

import importlib
from itertools import combinations
from time import perf_counter
from typing import Any

MODULE_PREFIX = "src." if __package__ in (None, "") else f"{__package__.rsplit('.', 1)[0]}."
problem_definition = importlib.import_module(f"{MODULE_PREFIX}problem_definition")

ConflictMatrix = dict[str, dict[str, int]]
Dataset = dict[str, list[dict[str, Any]]]
Schedule = dict[str, dict[str, Any]]
build_exam_sizes = problem_definition.build_exam_sizes
get_period_lookup = problem_definition.get_period_lookup
get_room_lookup = problem_definition.get_room_lookup

HARD_VIOLATION_PENALTY = 1_000_000
PROXIMITY_WEIGHTS = {1: 5, 2: 2}


def evaluate_schedule(
    schedule: Schedule,
    dataset: Dataset,
    conflict_matrix: ConflictMatrix,
    periods: list[dict[str, Any]],
    runtime_seconds: float = 0.0,
) -> dict[str, Any]:
    """Evaluate hard constraints and soft penalties for an exam schedule."""
    exam_ids = [str(exam["exam_id"]) for exam in dataset["exams"]]
    exam_sizes = build_exam_sizes(dataset)
    room_lookup = get_room_lookup(dataset)
    period_lookup = get_period_lookup(periods)

    scheduled_exam_ids = [exam_id for exam_id in exam_ids if _is_complete_assignment(schedule.get(exam_id))]
    missing_exam_count = len(exam_ids) - len(scheduled_exam_ids)
    invalid_period_count = _count_invalid_periods(schedule, scheduled_exam_ids, period_lookup)
    invalid_room_count = _count_invalid_rooms(schedule, scheduled_exam_ids, room_lookup)
    valid_period_exam_ids = _filter_valid_period_exam_ids(schedule, scheduled_exam_ids, period_lookup)

    student_conflicts = _count_student_conflicts(schedule, scheduled_exam_ids, conflict_matrix)
    room_conflicts = _count_room_conflicts(schedule, scheduled_exam_ids)
    capacity_violations = _count_capacity_violations(schedule, scheduled_exam_ids, exam_sizes, room_lookup)
    proximity_penalty = _calculate_proximity_penalty(schedule, valid_period_exam_ids, conflict_matrix, period_lookup)
    same_day_penalty = _calculate_same_day_penalty(schedule, valid_period_exam_ids, conflict_matrix, period_lookup)
    back_to_back_penalty = _calculate_back_to_back_penalty(schedule, valid_period_exam_ids, conflict_matrix, period_lookup)
    average_room_utilization = _calculate_average_room_utilization(schedule, scheduled_exam_ids, exam_sizes, room_lookup)

    hard_violations = (
        missing_exam_count
        + student_conflicts
        + room_conflicts
        + capacity_violations
        + invalid_period_count
        + invalid_room_count
    )
    total_cost = hard_violations * HARD_VIOLATION_PENALTY + proximity_penalty + same_day_penalty

    return {
        "scheduled_exam_count": len(scheduled_exam_ids),
        "missing_exam_count": missing_exam_count,
        "invalid_period_count": invalid_period_count,
        "invalid_room_count": invalid_room_count,
        "student_conflicts": student_conflicts,
        "room_conflicts": room_conflicts,
        "capacity_violations": capacity_violations,
        "proximity_penalty": proximity_penalty,
        "same_day_penalty": same_day_penalty,
        "back_to_back_penalty": back_to_back_penalty,
        "average_room_utilization": average_room_utilization,
        "total_cost": total_cost,
        "runtime_seconds": round(runtime_seconds, 6),
    }


def is_feasible_schedule(
    schedule: Schedule,
    dataset: Dataset,
    conflict_matrix: ConflictMatrix,
    periods: list[dict[str, Any]],
) -> bool:
    """Return True when all hard constraints are satisfied."""
    metrics = evaluate_schedule(schedule, dataset, conflict_matrix, periods)
    return (
        metrics["missing_exam_count"] == 0
        and metrics["invalid_period_count"] == 0
        and metrics["invalid_room_count"] == 0
        and metrics["student_conflicts"] == 0
        and metrics["room_conflicts"] == 0
        and metrics["capacity_violations"] == 0
    )


def is_assignment_feasible(
    schedule: Schedule,
    exam_id: str,
    period_id: str,
    room_id: str,
    exam_size: int,
    room_capacity: int,
    conflict_matrix: ConflictMatrix,
) -> bool:
    """Check whether one exam can be placed in a candidate period and room."""
    if exam_size > room_capacity:
        return False

    for other_exam_id, assignment in schedule.items():
        if other_exam_id == exam_id or not _is_complete_assignment(assignment):
            continue
        if str(assignment["period_id"]) != period_id:
            continue
        if str(assignment["room_id"]) == room_id:
            return False
        if conflict_matrix[exam_id][other_exam_id] > 0:
            return False
    return True


def calculate_cost(
    schedule: Schedule,
    dataset: Dataset,
    conflict_matrix: ConflictMatrix,
    periods: list[dict[str, Any]],
) -> int:
    """Calculate total cost without runtime bookkeeping."""
    return int(evaluate_schedule(schedule, dataset, conflict_matrix, periods)["total_cost"])


def timed_call(function: Any, *args: Any, **kwargs: Any) -> tuple[Any, float]:
    """Run a function and return its result with elapsed seconds."""
    start_time = perf_counter()
    result = function(*args, **kwargs)
    return result, perf_counter() - start_time


def _is_complete_assignment(assignment: dict[str, Any] | None) -> bool:
    if assignment is None:
        return False
    return bool(assignment.get("period_id") and assignment.get("room_id"))


def _count_invalid_periods(
    schedule: Schedule,
    exam_ids: list[str],
    period_lookup: dict[str, dict[str, Any]],
) -> int:
    return sum(1 for exam_id in exam_ids if str(schedule[exam_id]["period_id"]) not in period_lookup)


def _count_invalid_rooms(
    schedule: Schedule,
    exam_ids: list[str],
    room_lookup: dict[str, dict[str, Any]],
) -> int:
    return sum(1 for exam_id in exam_ids if str(schedule[exam_id]["room_id"]) not in room_lookup)


def _filter_valid_period_exam_ids(
    schedule: Schedule,
    exam_ids: list[str],
    period_lookup: dict[str, dict[str, Any]],
) -> list[str]:
    return [exam_id for exam_id in exam_ids if str(schedule[exam_id]["period_id"]) in period_lookup]


def _count_student_conflicts(schedule: Schedule, exam_ids: list[str], conflict_matrix: ConflictMatrix) -> int:
    conflicts = 0
    for first_id, second_id in combinations(exam_ids, 2):
        if schedule[first_id]["period_id"] == schedule[second_id]["period_id"]:
            conflicts += conflict_matrix[first_id][second_id]
    return conflicts


def _count_room_conflicts(schedule: Schedule, exam_ids: list[str]) -> int:
    occupied: dict[tuple[str, str], int] = {}
    for exam_id in exam_ids:
        assignment = schedule[exam_id]
        key = (str(assignment["period_id"]), str(assignment["room_id"]))
        occupied[key] = occupied.get(key, 0) + 1
    return sum(count - 1 for count in occupied.values() if count > 1)


def _count_capacity_violations(
    schedule: Schedule,
    exam_ids: list[str],
    exam_sizes: dict[str, int],
    room_lookup: dict[str, dict[str, Any]],
) -> int:
    violations = 0
    for exam_id in exam_ids:
        room_id = str(schedule[exam_id]["room_id"])
        room = room_lookup.get(room_id)
        if room is None:
            continue
        room_capacity = int(room["capacity"])
        if exam_sizes[exam_id] > room_capacity:
            violations += 1
    return violations


def _calculate_proximity_penalty(
    schedule: Schedule,
    exam_ids: list[str],
    conflict_matrix: ConflictMatrix,
    period_lookup: dict[str, dict[str, Any]],
) -> int:
    penalty = 0
    for first_id, second_id in combinations(exam_ids, 2):
        weight = conflict_matrix[first_id][second_id]
        if weight <= 0:
            continue
        first_index = int(period_lookup[str(schedule[first_id]["period_id"])]["period_index"])
        second_index = int(period_lookup[str(schedule[second_id]["period_id"])]["period_index"])
        distance = abs(first_index - second_index)
        if distance in PROXIMITY_WEIGHTS:
            penalty += weight * PROXIMITY_WEIGHTS[distance]
    return penalty


def _calculate_back_to_back_penalty(
    schedule: Schedule,
    exam_ids: list[str],
    conflict_matrix: ConflictMatrix,
    period_lookup: dict[str, dict[str, Any]],
) -> int:
    penalty = 0
    for first_id, second_id in combinations(exam_ids, 2):
        weight = conflict_matrix[first_id][second_id]
        if weight <= 0:
            continue
        first_index = int(period_lookup[str(schedule[first_id]["period_id"])]["period_index"])
        second_index = int(period_lookup[str(schedule[second_id]["period_id"])]["period_index"])
        if abs(first_index - second_index) == 1:
            penalty += weight * PROXIMITY_WEIGHTS[1]
    return penalty


def _calculate_same_day_penalty(
    schedule: Schedule,
    exam_ids: list[str],
    conflict_matrix: ConflictMatrix,
    period_lookup: dict[str, dict[str, Any]],
) -> int:
    penalty = 0
    for first_id, second_id in combinations(exam_ids, 2):
        weight = conflict_matrix[first_id][second_id]
        if weight <= 0:
            continue
        first_period = period_lookup[str(schedule[first_id]["period_id"])]
        second_period = period_lookup[str(schedule[second_id]["period_id"])]
        same_day = first_period["day"] == second_period["day"]
        different_slot = first_period["slot"] != second_period["slot"]
        if same_day and different_slot:
            penalty += weight
    return penalty


def _calculate_average_room_utilization(
    schedule: Schedule,
    exam_ids: list[str],
    exam_sizes: dict[str, int],
    room_lookup: dict[str, dict[str, Any]],
) -> float:
    total_utilization = 0.0
    valid_room_count = 0
    for exam_id in exam_ids:
        room_id = str(schedule[exam_id]["room_id"])
        room = room_lookup.get(room_id)
        if room is None:
            continue
        room_capacity = int(room["capacity"])
        if room_capacity <= 0:
            continue
        total_utilization += exam_sizes[exam_id] / room_capacity
        valid_room_count += 1
    if valid_room_count == 0:
        return 0.0
    return round(total_utilization / valid_room_count, 6)
