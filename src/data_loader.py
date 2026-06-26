from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

REQUIRED_SCHEMAS = {
    "exams": [
        "exam_id",
        "course_code",
        "course_name",
        "study_year",
        "semester",
        "exam_duration_minutes",
    ],
    "students": ["student_id", "index_number", "study_year", "enrollment_year"],
    "registrations": ["registration_id", "student_id", "exam_id", "attempt_no"],
    "rooms": ["room_id", "room_name", "capacity", "has_computers"],
}

DATA_FILES = {
    "exams": "exams.csv",
    "students": "students.csv",
    "registrations": "student_exam_registrations.csv",
    "rooms": "rooms.csv",
}

INTEGER_FIELDS = {
    "study_year",
    "semester",
    "exam_duration_minutes",
    "enrollment_year",
    "attempt_no",
    "capacity",
}


Dataset = dict[str, list[dict[str, Any]]]


def load_dataset(data_dir: str | Path | None = None) -> Dataset:
    """Load the raw CSV dataset and parse primitive field types."""
    raw_dir = Path(data_dir) if data_dir is not None else DEFAULT_RAW_DATA_DIR

    dataset = {
        key: _read_csv(raw_dir / filename, REQUIRED_SCHEMAS[key])
        for key, filename in DATA_FILES.items()
    }
    validate_dataset(dataset)
    return dataset


def validate_dataset(dataset: Dataset) -> None:
    """Validate references between loaded CSV tables."""
    exam_ids = {str(row["exam_id"]) for row in dataset["exams"]}
    student_ids = {str(row["student_id"]) for row in dataset["students"]}
    room_ids = {str(row["room_id"]) for row in dataset["rooms"]}

    if len(exam_ids) != len(dataset["exams"]):
        raise ValueError("Duplicate exam_id values found")
    if len(student_ids) != len(dataset["students"]):
        raise ValueError("Duplicate student_id values found")
    if len(room_ids) != len(dataset["rooms"]):
        raise ValueError("Duplicate room_id values found")

    for room in dataset["rooms"]:
        capacity = int(room["capacity"])
        if capacity <= 0:
            raise ValueError(f"Room capacity must be positive for room_id: {room['room_id']}")

    registration_ids: set[str] = set()
    student_exam_pairs: set[tuple[str, str]] = set()

    for registration in dataset["registrations"]:
        registration_id = str(registration["registration_id"])
        student_id = str(registration["student_id"])
        exam_id = str(registration["exam_id"])

        if registration_id in registration_ids:
            raise ValueError(f"Duplicate registration_id value found: {registration_id}")
        if student_id not in student_ids:
            raise ValueError(f"Registration references unknown student_id: {student_id}")
        if exam_id not in exam_ids:
            raise ValueError(f"Registration references unknown exam_id: {exam_id}")

        pair = (student_id, exam_id)
        if pair in student_exam_pairs:
            raise ValueError(f"Duplicate student/exam registration found: {student_id}, {exam_id}")

        registration_ids.add(registration_id)
        student_exam_pairs.add(pair)


def _read_csv(path: Path, expected_header: list[str]) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"Missing required CSV file: {path}")

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != expected_header:
            raise ValueError(
                f"Unexpected schema in {path}. Expected {expected_header}, got {reader.fieldnames}"
            )
        return [_parse_row(row) for row in reader]


def _parse_row(row: dict[str, str]) -> dict[str, Any]:
    parsed: dict[str, Any] = {}
    for key, value in row.items():
        if key in INTEGER_FIELDS:
            parsed[key] = int(value)
        elif key == "has_computers":
            parsed[key] = value.strip().lower() == "true"
        else:
            parsed[key] = value
    return parsed
