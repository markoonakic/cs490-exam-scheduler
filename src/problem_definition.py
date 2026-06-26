from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

Dataset = dict[str, list[dict[str, Any]]]
ConflictMatrix = dict[str, dict[str, int]]
Schedule = dict[str, dict[str, Any]]

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
SLOTS_PER_DAY = 4
PERIOD_COUNT = len(DAY_NAMES) * SLOTS_PER_DAY


def create_periods() -> list[dict[str, Any]]:
    """Create the fixed 5 day x 4 slot period model."""
    periods: list[dict[str, Any]] = []
    period_index = 1
    for day_index, day_name in enumerate(DAY_NAMES, start=1):
        for slot in range(1, SLOTS_PER_DAY + 1):
            periods.append(
                {
                    "period_id": f"P{period_index:02d}",
                    "day": day_index,
                    "day_name": day_name,
                    "slot": slot,
                    "period_index": period_index - 1,
                }
            )
            period_index += 1
    return periods


def build_exam_sizes(dataset: Dataset) -> dict[str, int]:
    """Count registered students per exam."""
    counts = Counter(str(row["exam_id"]) for row in dataset["registrations"])
    return {str(exam["exam_id"]): counts[str(exam["exam_id"])] for exam in dataset["exams"]}


def build_student_exam_map(dataset: Dataset) -> dict[str, set[str]]:
    """Build student to registered exams lookup."""
    student_exams: dict[str, set[str]] = defaultdict(set)
    for registration in dataset["registrations"]:
        student_exams[str(registration["student_id"])].add(str(registration["exam_id"]))
    return dict(student_exams)


def build_exam_student_map(dataset: Dataset) -> dict[str, set[str]]:
    """Build exam to registered students lookup."""
    exam_students: dict[str, set[str]] = defaultdict(set)
    for registration in dataset["registrations"]:
        exam_students[str(registration["exam_id"])].add(str(registration["student_id"]))
    for exam in dataset["exams"]:
        exam_students.setdefault(str(exam["exam_id"]), set())
    return dict(exam_students)


def build_conflict_matrix(dataset: Dataset) -> ConflictMatrix:
    """Build a symmetric matrix of shared students between distinct exam pairs."""
    exam_ids = [str(exam["exam_id"]) for exam in dataset["exams"]]
    matrix: ConflictMatrix = {exam_id: {other_id: 0 for other_id in exam_ids} for exam_id in exam_ids}

    for exam_ids_for_student in build_student_exam_map(dataset).values():
        ordered_ids = sorted(exam_ids_for_student)
        for index, exam_id in enumerate(ordered_ids):
            for other_id in ordered_ids[index + 1 :]:
                matrix[exam_id][other_id] += 1
                matrix[other_id][exam_id] += 1

    return matrix


def build_exam_summary(dataset: Dataset, conflict_matrix: ConflictMatrix) -> list[dict[str, Any]]:
    """Create per-exam summary rows for downstream analysis."""
    exam_sizes = build_exam_sizes(dataset)
    rows: list[dict[str, Any]] = []
    for exam in sorted(dataset["exams"], key=lambda row: str(row["exam_id"])):
        exam_id = str(exam["exam_id"])
        conflict_count = sum(1 for other_id, value in conflict_matrix[exam_id].items() if other_id != exam_id and value > 0)
        conflict_weight = sum(value for other_id, value in conflict_matrix[exam_id].items() if other_id != exam_id)
        rows.append(
            {
                "exam_id": exam_id,
                "course_code": exam["course_code"],
                "course_name": exam["course_name"],
                "study_year": exam["study_year"],
                "semester": exam["semester"],
                "exam_duration_minutes": exam["exam_duration_minutes"],
                "registered_students": exam_sizes[exam_id],
                "conflicting_exam_count": conflict_count,
                "conflict_weight": conflict_weight,
            }
        )
    return rows


def build_student_load_summary(dataset: Dataset) -> list[dict[str, Any]]:
    """Create per-student exam load summary rows."""
    student_exams = build_student_exam_map(dataset)
    rows: list[dict[str, Any]] = []
    for student in sorted(dataset["students"], key=lambda row: str(row["student_id"])):
        student_id = str(student["student_id"])
        exam_ids = sorted(student_exams.get(student_id, set()))
        rows.append(
            {
                "student_id": student_id,
                "index_number": student["index_number"],
                "study_year": student["study_year"],
                "enrollment_year": student["enrollment_year"],
                "registered_exam_count": len(exam_ids),
                "registered_exam_ids": ";".join(exam_ids),
            }
        )
    return rows


def get_exam_lookup(dataset: Dataset) -> dict[str, dict[str, Any]]:
    return {str(exam["exam_id"]): exam for exam in dataset["exams"]}


def get_room_lookup(dataset: Dataset) -> dict[str, dict[str, Any]]:
    return {str(room["room_id"]): room for room in dataset["rooms"]}


def get_period_lookup(periods: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {str(period["period_id"]): period for period in periods}
