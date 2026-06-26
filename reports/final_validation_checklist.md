# Finalna validaciona lista

## Osnovne informacije

- Predmet: CS490 - Projekat primene vestacke inteligencije
- Tema projekta: Inteligentni sistem za generisanje rasporeda ispita primenom algoritama pretrazivanja i optimizacije
- Student: Marko Nakic
- Datum: 14. jun 2026.

## 1. Aktivnosti

| Aktivnost | Status | Dokaz |
| --- | --- | --- |
| Aktivnost 2 - skup podataka | Zavrseno | `reports/aktivnost_2_skup_podataka_draft.md`, `notebooks/aktivnost_2_skup_podataka.ipynb`, `data/raw/*.csv` |
| Aktivnost 3 - EDA i priprema | Zavrseno | `reports/aktivnost_3_eda_i_priprema.md`, `notebooks/aktivnost_3_eda_i_priprema.ipynb`, `data/processed/conflict_matrix.csv`, `data/processed/exam_summary.csv` |
| Aktivnost 4 - prvi algoritam | Zavrseno | `reports/aktivnost_4_prvi_algoritam.md`, `notebooks/aktivnost_4_prvi_algoritam.ipynb`, `src/algorithms.py`, `data/processed/schedule_greedy.csv`, `data/processed/schedule_hill_climbing.csv` |
| Aktivnost 5 - evaluacija | Zavrseno | `reports/aktivnost_5_evaluacija.md`, `notebooks/aktivnost_5_evaluacija.ipynb`, `data/processed/schedule_simulated_annealing.csv`, `data/processed/algorithm_comparison.csv` |

## 2. Nivo 1 zahtevi

| Zahtev | Status | Dokaz |
| --- | --- | --- |
| Definisan problem rasporedjivanja | Ispunjeno | `project_requirements.txt`, `src/problem_definition.py` |
| Definisan prostor stanja, pocetno i ciljno stanje | Ispunjeno | `project_requirements.txt` |
| Definisana hard i soft ogranicenja | Ispunjeno | `project_requirements.txt`, `src/evaluation.py` |
| Implementirana heuristika | Ispunjeno | `src/algorithms.py` - redosled ispita po konfliktima i velicini |
| Implementirana najmanje dva algoritma | Ispunjeno | Greedy, Hill Climbing, Simulated Annealing u `src/algorithms.py` |
| Generisan raspored ispita | Ispunjeno | `data/processed/schedule_greedy.csv`, `schedule_hill_climbing.csv`, `schedule_simulated_annealing.csv` |
| Poredjenje algoritama | Ispunjeno | `data/processed/algorithm_comparison.csv`, `reports/aktivnost_5_evaluacija.md` |
| Notebook prilozi | Ispunjeno | `notebooks/aktivnost_3_eda_i_priprema.ipynb`, `notebooks/aktivnost_4_prvi_algoritam.ipynb`, `notebooks/aktivnost_5_evaluacija.ipynb`, `notebooks/finalni_tok_rada.ipynb` |
| Project requirements fajl | Ispunjeno | `project_requirements.txt` |

## 3. Nivo 2 zahtevi

| Zahtev | Status | Dokaz |
| --- | --- | --- |
| GitHub-ready struktura projekta | Ispunjeno | `README.md`, `src/`, `tests/`, `data/`, `reports/`, `notebooks/`, `app/` |
| README sa opisom projekta i komandama | Ispunjeno | `README.md` |
| Requirements/env fajl | Ispunjeno | `requirements.txt` |
| Streamlit aplikacija | Ispunjeno | `app/streamlit_app.py` |
| Jasna arhitektura | Ispunjeno | `project_requirements.txt`, `README.md` |

## 4. Nivo 3 zahtevi

| Zahtev | Status | Dokaz |
| --- | --- | --- |
| Testovi za ucitavanje i validaciju podataka | Ispunjeno | `tests/test_data_loader.py`, `tests/test_generate_dataset.py` |
| Testovi za konflikte i definiciju problema | Ispunjeno | `tests/test_problem_definition.py` |
| Testovi za kapacitete i evaluaciju | Ispunjeno | `tests/test_evaluation.py` |
| Testovi za generisanje rasporeda | Ispunjeno | `tests/test_algorithms.py` |
| Testovi za izlazne CSV fajlove | Ispunjeno | `tests/test_schedule_generator.py` |
| Automatizovana validacija | Ispunjeno | `python3 -m unittest discover -s tests -v`, `python3 -m compileall src tests app` |

## 5. Rezultat algoritama

Trenutni obradjeni izlaz pokazuje da sva tri algoritma rasporedjuju svih 50 ispita bez hard prekrsaja.

| Algoritam | Rasporedjenih ispita | Hard prekrsaji | Ukupna cena |
| --- | ---: | ---: | ---: |
| Greedy | 50 | 0 | 1594 |
| Hill Climbing | 50 | 0 | 1512 |
| Simulated Annealing | 50 | 0 | 1536 |

Najbolji rezultat prema glavnoj metrici `total_cost` trenutno ima Hill Climbing.

## 6. Zavrsna napomena

Projekat ima kompletan tok: generisanje podataka, EDA, pripremu konflikata, tri algoritma, evaluaciju, testove, dokumentaciju, notebook priloge i opcioni Streamlit prikaz rezultata.
