from __future__ import annotations

import csv
import importlib
import sys
from pathlib import Path
from typing import Any

try:
    st: Any | None = importlib.import_module("streamlit")
except ModuleNotFoundError:  # pragma: no cover - optional UI dependency
    st = None

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.schedule_generator import generate_outputs  # noqa: E402

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

RAW_FILES = {
    "Ispiti": RAW_DATA_DIR / "exams.csv",
    "Studenti": RAW_DATA_DIR / "students.csv",
    "Prijave ispita": RAW_DATA_DIR / "student_exam_registrations.csv",
    "Ucionice": RAW_DATA_DIR / "rooms.csv",
}

SCHEDULE_FILES = {
    "greedy": PROCESSED_DATA_DIR / "schedule_greedy.csv",
    "hill_climbing": PROCESSED_DATA_DIR / "schedule_hill_climbing.csv",
    "simulated_annealing": PROCESSED_DATA_DIR / "schedule_simulated_annealing.csv",
}

COMPARISON_FILE = PROCESSED_DATA_DIR / "algorithm_comparison.csv"


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    """Read a CSV file as a list of dictionaries."""
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def count_csv_rows(path: Path) -> int:
    """Count rows in a CSV file without loading optional dependencies."""
    return len(read_csv_rows(path))


def build_dataset_summary() -> list[dict[str, Any]]:
    """Create a small summary table for raw dataset files."""
    return [
        {
            "Deo skupa podataka": label,
            "Fajl": path.relative_to(PROJECT_ROOT).as_posix(),
            "Broj redova": count_csv_rows(path),
        }
        for label, path in RAW_FILES.items()
    ]


def build_metric_table(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Select the most important algorithm metrics for display."""
    selected_rows: list[dict[str, Any]] = []
    for row in rows:
        hard_violations = sum(
            int(row[field])
            for field in [
                "missing_exam_count",
                "invalid_period_count",
                "invalid_room_count",
                "student_conflicts",
                "room_conflicts",
                "capacity_violations",
            ]
        )
        selected_rows.append(
            {
                "Algoritam": row["algorithm"],
                "Rasporedjeni ispiti": int(row["scheduled_exam_count"]),
                "Hard prekrsaji": hard_violations,
                "Proximity": int(row["proximity_penalty"]),
                "Same-day": int(row["same_day_penalty"]),
                "Back-to-back": int(row["back_to_back_penalty"]),
                "Prosecna popunjenost": float(row["average_room_utilization"]),
                "Ukupna cena": int(row["total_cost"]),
                "Vreme (s)": float(row["runtime_seconds"]),
            }
        )
    return selected_rows


def build_schedule_table(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Select readable schedule columns for display."""
    return [
        {
            "Ispit": row["exam_id"],
            "Sifra": row["course_code"],
            "Predmet": row["course_name"],
            "Studenata": int(row["registered_students"]),
            "Termin": row["period_id"],
            "Dan": row["day_name"],
            "Slot": int(row["slot"]),
            "Ucionica": row["room_name"],
            "Kapacitet": int(row["capacity"]),
        }
        for row in rows
    ]


def render_app() -> None:
    """Render the Streamlit user interface."""
    if st is None:
        print("Streamlit nije instaliran. Instalirajte zavisnosti komandom: python3 -m pip install -r requirements.txt")
        return

    st.set_page_config(page_title="CS490 raspored ispita", layout="wide")
    st.title("CS490 - Inteligentni raspored ispita")
    st.write(
        "Aplikacija prikazuje generisane CSV izlaze za raspored ispita, poredjenje algoritama "
        "i izabrani raspored po algoritmu."
    )

    if st.button("Regenerisi obradjene izlaze"):
        with st.spinner("Generisanje rasporeda i metrika je u toku..."):
            output_paths = generate_outputs()
        st.success(f"Generisano je {len(output_paths)} izlaza u direktorijumu data/processed/.")

    st.header("Skup podataka")
    st.dataframe(build_dataset_summary(), use_container_width=True)

    st.header("Poredjenje algoritama")
    comparison_rows = read_csv_rows(COMPARISON_FILE)
    if not comparison_rows:
        st.warning("Fajl algorithm_comparison.csv nije pronadjen. Pokrenite generisanje izlaza.")
        return

    metric_rows = build_metric_table(comparison_rows)
    st.dataframe(metric_rows, use_container_width=True)

    best_row = min(metric_rows, key=lambda row: row["Ukupna cena"])
    st.info(f"Najbolja ukupna cena trenutno: {best_row['Algoritam']} ({best_row['Ukupna cena']}).")

    st.header("Raspored po algoritmu")
    selected_algorithm = st.selectbox("Izaberite algoritam", list(SCHEDULE_FILES.keys()))
    schedule_rows = read_csv_rows(SCHEDULE_FILES[selected_algorithm])
    if not schedule_rows:
        st.warning("Raspored za izabrani algoritam nije pronadjen.")
        return

    st.dataframe(build_schedule_table(schedule_rows), use_container_width=True)


if __name__ == "__main__":
    render_app()
