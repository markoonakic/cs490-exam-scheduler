from __future__ import annotations

import csv
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

EXAM_COUNT = 50
ROOM_COUNT = 10
DEFAULT_STUDENT_COUNT = 180
DEFAULT_SEED = 42
MIN_REGISTRATIONS_PER_EXAM = 8

COURSE_CATALOG = {
    1: [
        "Uvod u programiranje",
        "Matematika 1",
        "Matematika 2",
        "Diskretne strukture",
        "Osnove informacionih sistema",
        "Arhitektura racunara",
        "Programiranje 2",
        "Verovatnoca i statistika",
        "Operativni sistemi",
        "Baze podataka",
        "Objektno orijentisano programiranje",
        "Web tehnologije",
    ],
    2: [
        "Algoritmi i strukture podataka",
        "Softversko inzenjerstvo",
        "Racunarske mreze",
        "Interakcija covek racunar",
        "Internet programiranje",
        "Projektovanje baza podataka",
        "Analiza i dizajn sistema",
        "Programski jezici",
        "Mobilno programiranje",
        "Uvod u vestacku inteligenciju",
        "Sigurnost informacionih sistema",
        "Distribuirani sistemi",
        "Numericke metode",
    ],
    3: [
        "Masinsko ucenje",
        "Data mining",
        "Optimizacioni algoritmi",
        "Teorija grafova",
        "Cloud racunarstvo",
        "DevOps osnove",
        "Obrada prirodnog jezika",
        "Prepoznavanje obrazaca",
        "Napredne baze podataka",
        "Softverska arhitektura",
        "Analitika podataka",
        "Vizuelizacija podataka",
    ],
    4: [
        "Projektovanje inteligentnih sistema",
        "Napredna vestacka inteligencija",
        "Sistemi preporuke",
        "Planiranje i rasporedjivanje",
        "Robusna optimizacija",
        "Multiagentni sistemi",
        "Ekspertski sistemi",
        "Simulacija i modelovanje",
        "Racunska inteligencija",
        "Kvantitativna analiza podataka",
        "Upravljanje projektima",
        "Istrazivacke metode",
        "Projektna praksa",
    ],
}

ROOM_BLUEPRINTS = [
    ("Racunarski kabinet A1", 24, True),
    ("Racunarski kabinet A2", 28, True),
    ("Amfiteatar B1", 120, False),
    ("Ucionica C1", 40, False),
    ("Ucionica C2", 36, False),
    ("Ucionica C3", 32, False),
    ("Laboratorija D1", 22, True),
    ("Laboratorija D2", 20, True),
    ("Amfiteatar E1", 90, False),
    ("Seminarska sala F1", 26, False),
]


def build_dataset(student_count: int = DEFAULT_STUDENT_COUNT, seed: int = DEFAULT_SEED) -> dict[str, list[dict[str, Any]]]:
    if not 100 <= student_count <= 300:
        raise ValueError("student_count must be between 100 and 300")

    rng = random.Random(seed)
    exams = _build_exams(rng)
    students = _build_students(student_count, rng)
    rooms = _build_rooms()
    registrations = _build_registrations(exams, students, rng)

    return {
        "exams": exams,
        "students": students,
        "registrations": registrations,
        "rooms": rooms,
    }


def write_dataset(output_dir: Path, dataset: dict[str, list[dict[str, Any]]]) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)

    output_paths = {
        "exams": output_dir / "exams.csv",
        "students": output_dir / "students.csv",
        "registrations": output_dir / "student_exam_registrations.csv",
        "rooms": output_dir / "rooms.csv",
    }

    _write_csv(output_paths["exams"], dataset["exams"])
    _write_csv(output_paths["students"], dataset["students"])
    _write_csv(output_paths["registrations"], dataset["registrations"])
    _write_csv(output_paths["rooms"], dataset["rooms"])

    return output_paths


def _build_exams(rng: random.Random) -> list[dict[str, Any]]:
    exams: list[dict[str, Any]] = []
    exam_counter = 1

    for study_year in sorted(COURSE_CATALOG):
        for course_index, course_name in enumerate(COURSE_CATALOG[study_year], start=1):
            semester = 1 if course_index % 2 else 2
            exams.append(
                {
                    "exam_id": f"EX{exam_counter:03d}",
                    "course_code": f"CS{study_year}{course_index:02d}",
                    "course_name": course_name,
                    "study_year": study_year,
                    "semester": semester,
                    "exam_duration_minutes": rng.choice([90, 120, 120, 150]),
                }
            )
            exam_counter += 1

    if len(exams) != EXAM_COUNT:
        raise RuntimeError(f"Expected {EXAM_COUNT} exams, got {len(exams)}")

    return exams


def _build_students(student_count: int, rng: random.Random) -> list[dict[str, Any]]:
    year_distribution = _split_student_count(student_count, 4)
    students: list[dict[str, Any]] = []
    student_counter = 1
    current_academic_year = 2026

    for study_year, year_count in enumerate(year_distribution, start=1):
        enrollment_year = current_academic_year - study_year
        for year_serial in range(1, year_count + 1):
            students.append(
                {
                    "student_id": f"ST{student_counter:03d}",
                    "index_number": f"{enrollment_year}/{year_serial:03d}",
                    "study_year": study_year,
                    "enrollment_year": enrollment_year,
                }
            )
            student_counter += 1

    rng.shuffle(students)
    students.sort(key=lambda row: row["student_id"])
    return students


def _build_rooms() -> list[dict[str, Any]]:
    rooms = []
    for room_index, (room_name, capacity, has_computers) in enumerate(ROOM_BLUEPRINTS, start=1):
        rooms.append(
            {
                "room_id": f"RM{room_index:02d}",
                "room_name": room_name,
                "capacity": capacity,
                "has_computers": str(has_computers).lower(),
            }
        )

    if len(rooms) != ROOM_COUNT:
        raise RuntimeError(f"Expected {ROOM_COUNT} rooms, got {len(rooms)}")

    return rooms


def _build_registrations(
    exams: list[dict[str, Any]],
    students: list[dict[str, Any]],
    rng: random.Random,
) -> list[dict[str, Any]]:
    exams_by_year: dict[int, list[str]] = defaultdict(list)
    exam_year_lookup = {}

    for exam in exams:
        exam_id = str(exam["exam_id"])
        study_year = int(exam["study_year"])
        exams_by_year[study_year].append(exam_id)
        exam_year_lookup[exam_id] = study_year

    registrations: list[dict[str, Any]] = []
    registration_counter = 1
    used_pairs: set[tuple[str, str]] = set()

    for student in students:
        student_id = str(student["student_id"])
        study_year = int(student["study_year"])

        current_year_pool = exams_by_year[study_year]
        current_year_count = min(len(current_year_pool), rng.randint(4, 6))
        selected_exam_ids = set(rng.sample(current_year_pool, current_year_count))

        if study_year > 1:
            previous_year_pool = exams_by_year[study_year - 1]
            carry_over_count = min(len(previous_year_pool), rng.randint(0, 2))
            selected_exam_ids.update(rng.sample(previous_year_pool, carry_over_count))

        for exam_id in sorted(selected_exam_ids):
            pair = (student_id, exam_id)
            if pair in used_pairs:
                continue

            registrations.append(
                {
                    "registration_id": f"REG{registration_counter:04d}",
                    "student_id": student_id,
                    "exam_id": exam_id,
                    "attempt_no": 1,
                }
            )
            used_pairs.add(pair)
            registration_counter += 1

    exam_registration_counter = Counter(row["exam_id"] for row in registrations)

    for exam in exams:
        exam_id = str(exam["exam_id"])
        study_year = int(exam["study_year"])

        eligible_students = [
            student for student in students if int(student["study_year"]) >= study_year
        ]
        rng.shuffle(eligible_students)

        while exam_registration_counter[exam_id] < MIN_REGISTRATIONS_PER_EXAM and eligible_students:
            candidate = eligible_students.pop()
            student_id = str(candidate["student_id"])
            pair = (student_id, exam_id)
            if pair in used_pairs:
                continue

            registrations.append(
                {
                    "registration_id": f"REG{registration_counter:04d}",
                    "student_id": student_id,
                    "exam_id": exam_id,
                    "attempt_no": 1,
                }
            )
            used_pairs.add(pair)
            exam_registration_counter[exam_id] += 1
            registration_counter += 1

    registrations.sort(key=lambda row: row["registration_id"])
    return registrations


def _split_student_count(student_count: int, bucket_count: int) -> list[int]:
    base_size = student_count // bucket_count
    remainder = student_count % bucket_count

    distribution = [base_size for _ in range(bucket_count)]
    for index in range(remainder):
        distribution[index] += 1

    return distribution


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty dataset to {path}")

    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    output_dir = project_root / "data" / "raw"

    dataset = build_dataset()
    output_paths = write_dataset(output_dir, dataset)

    for key, path in output_paths.items():
        print(f"{key}: {path}")


if __name__ == "__main__":
    main()
