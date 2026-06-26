from __future__ import annotations

import importlib
import math
import random
from typing import Any

MODULE_PREFIX = "src." if __package__ in (None, "") else f"{__package__.rsplit('.', 1)[0]}."
evaluation = importlib.import_module(f"{MODULE_PREFIX}evaluation")
problem_definition = importlib.import_module(f"{MODULE_PREFIX}problem_definition")

ConflictMatrix = dict[str, dict[str, int]]
Dataset = dict[str, list[dict[str, Any]]]
Schedule = dict[str, dict[str, Any]]
calculate_cost = evaluation.calculate_cost
is_assignment_feasible = evaluation.is_assignment_feasible
build_exam_sizes = problem_definition.build_exam_sizes

DEFAULT_RANDOM_SEED = 42


def greedy_schedule(dataset: Dataset, conflict_matrix: ConflictMatrix, periods: list[dict[str, Any]]) -> Schedule:
    """Build a deterministic feasible schedule by graph-ordering exams."""
    exam_sizes = build_exam_sizes(dataset)
    rooms = sorted(dataset["rooms"], key=lambda row: (int(row["capacity"]), str(row["room_id"])))
    ordered_exams = _order_exams(dataset, conflict_matrix, exam_sizes)

    schedule: Schedule = {}
    for exam_id in ordered_exams:
        best_assignment: dict[str, Any] | None = None
        best_score: tuple[float, int, int, str] | None = None

        for period in periods:
            for room in rooms:
                room_capacity = int(room["capacity"])
                if not is_assignment_feasible(
                    schedule,
                    exam_id,
                    str(period["period_id"]),
                    str(room["room_id"]),
                    exam_sizes[exam_id],
                    room_capacity,
                    conflict_matrix,
                ):
                    continue

                soft_penalty = _incremental_soft_penalty(schedule, exam_id, period, conflict_matrix, periods)
                room_waste = room_capacity - exam_sizes[exam_id]
                score = (soft_penalty, room_waste, int(period["period_index"]), str(room["room_id"]))
                if best_score is None or score < best_score:
                    best_score = score
                    best_assignment = _make_assignment(period, room)

        if best_assignment is None:
            raise RuntimeError(f"Unable to place exam {exam_id} without hard constraint violations")
        schedule[exam_id] = best_assignment

    return schedule


def hill_climbing_schedule(
    dataset: Dataset,
    conflict_matrix: ConflictMatrix,
    periods: list[dict[str, Any]],
    seed: int = DEFAULT_RANDOM_SEED,
    max_passes: int = 15,
) -> Schedule:
    """Improve the greedy schedule by accepting only better single-exam moves."""
    rng = random.Random(seed)
    current = greedy_schedule(dataset, conflict_matrix, periods)
    current_cost = calculate_cost(current, dataset, conflict_matrix, periods)
    exam_sizes = build_exam_sizes(dataset)
    rooms = sorted(dataset["rooms"], key=lambda row: (int(row["capacity"]), str(row["room_id"])))
    exam_ids = sorted(current)

    for _ in range(max_passes):
        improved = False
        ordered_exam_ids = exam_ids[:]
        rng.shuffle(ordered_exam_ids)

        for exam_id in ordered_exam_ids:
            candidates = _candidate_assignments(periods, rooms)
            rng.shuffle(candidates)
            for period, room in candidates:
                if _same_assignment(current[exam_id], period, room):
                    continue
                if not is_assignment_feasible(
                    current,
                    exam_id,
                    str(period["period_id"]),
                    str(room["room_id"]),
                    exam_sizes[exam_id],
                    int(room["capacity"]),
                    conflict_matrix,
                ):
                    continue

                candidate = _copy_schedule(current)
                candidate[exam_id] = _make_assignment(period, room)
                candidate_cost = calculate_cost(candidate, dataset, conflict_matrix, periods)
                if candidate_cost < current_cost:
                    current = candidate
                    current_cost = candidate_cost
                    improved = True
                    break
            if improved:
                break

        if not improved:
            break

    return current


def simulated_annealing_schedule(
    dataset: Dataset,
    conflict_matrix: ConflictMatrix,
    periods: list[dict[str, Any]],
    seed: int = DEFAULT_RANDOM_SEED,
    max_iterations: int = 2500,
    initial_temperature: float = 50.0,
    cooling_rate: float = 0.995,
) -> Schedule:
    """Improve the greedy schedule with deterministic simulated annealing."""
    rng = random.Random(seed)
    current = greedy_schedule(dataset, conflict_matrix, periods)
    current_cost = calculate_cost(current, dataset, conflict_matrix, periods)
    best = _copy_schedule(current)
    best_cost = current_cost

    exam_sizes = build_exam_sizes(dataset)
    rooms = sorted(dataset["rooms"], key=lambda row: (int(row["capacity"]), str(row["room_id"])))
    exam_ids = sorted(current)
    temperature = initial_temperature

    for _ in range(max_iterations):
        exam_id = rng.choice(exam_ids)
        period = rng.choice(periods)
        room = rng.choice(rooms)

        if _same_assignment(current[exam_id], period, room):
            temperature *= cooling_rate
            continue
        if not is_assignment_feasible(
            current,
            exam_id,
            str(period["period_id"]),
            str(room["room_id"]),
            exam_sizes[exam_id],
            int(room["capacity"]),
            conflict_matrix,
        ):
            temperature *= cooling_rate
            continue

        candidate = _copy_schedule(current)
        candidate[exam_id] = _make_assignment(period, room)
        candidate_cost = calculate_cost(candidate, dataset, conflict_matrix, periods)
        delta = candidate_cost - current_cost

        if delta < 0 or rng.random() < math.exp(-delta / max(temperature, 0.000001)):
            current = candidate
            current_cost = candidate_cost
            if current_cost < best_cost:
                best = _copy_schedule(current)
                best_cost = current_cost

        temperature *= cooling_rate

    return best


def _order_exams(dataset: Dataset, conflict_matrix: ConflictMatrix, exam_sizes: dict[str, int]) -> list[str]:
    exam_ids = [str(exam["exam_id"]) for exam in dataset["exams"]]
    return sorted(
        exam_ids,
        key=lambda exam_id: (
            -sum(1 for other_id, value in conflict_matrix[exam_id].items() if other_id != exam_id and value > 0),
            -sum(value for other_id, value in conflict_matrix[exam_id].items() if other_id != exam_id),
            -exam_sizes[exam_id],
            exam_id,
        ),
    )


def _incremental_soft_penalty(
    schedule: Schedule,
    exam_id: str,
    period: dict[str, Any],
    conflict_matrix: ConflictMatrix,
    periods: list[dict[str, Any]],
) -> int:
    period_lookup = {str(row["period_id"]): row for row in periods}
    penalty = 0
    for other_exam_id, assignment in schedule.items():
        weight = conflict_matrix[exam_id][other_exam_id]
        if weight <= 0:
            continue
        other_period = period_lookup[str(assignment["period_id"])]
        distance = abs(int(period["period_index"]) - int(other_period["period_index"]))
        if distance == 1:
            penalty += weight * 5
        elif distance == 2:
            penalty += weight * 2
        if period["day"] == other_period["day"] and period["slot"] != other_period["slot"]:
            penalty += weight
    return penalty


def _candidate_assignments(
    periods: list[dict[str, Any]], rooms: list[dict[str, Any]]
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    return [(period, room) for period in periods for room in rooms]


def _make_assignment(period: dict[str, Any], room: dict[str, Any]) -> dict[str, Any]:
    return {
        "period_id": period["period_id"],
        "day": period["day"],
        "day_name": period["day_name"],
        "slot": period["slot"],
        "period_index": period["period_index"],
        "room_id": room["room_id"],
        "room_name": room["room_name"],
        "room_capacity": room["capacity"],
    }


def _same_assignment(assignment: dict[str, Any], period: dict[str, Any], room: dict[str, Any]) -> bool:
    return assignment["period_id"] == period["period_id"] and assignment["room_id"] == room["room_id"]


def _copy_schedule(schedule: Schedule) -> Schedule:
    return {exam_id: assignment.copy() for exam_id, assignment in schedule.items()}
