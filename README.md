# CS490 projekat - Inteligentni raspored ispita

Ovaj projekat implementira jednostavan inteligentni sistem za generisanje rasporeda ispita primenom algoritama pretrazivanja i optimizacije.

Tema projekta je modelovana kao problem rasporedjivanja ispita u termine i ucionice, uz postovanje studentskih konflikata i kapaciteta prostorija.

## Skup podataka

Podaci su sinteticki generisani deterministicki pomocu skripte `src/generate_dataset.py` i semena `42`.

Raw podaci su u direktorijumu `data/raw/`:

| Fajl | Opis | Broj redova |
| --- | --- | ---: |
| `exams.csv` | spisak ispita | 50 |
| `students.csv` | spisak studenata | 180 |
| `student_exam_registrations.csv` | prijave ispita | 1028 |
| `rooms.csv` | ucionice i kapaciteti | 10 |

Obradjeni izlazi su u `data/processed/`:

- `conflict_matrix.csv`
- `exam_summary.csv`
- `student_load_summary.csv`
- `schedule_greedy.csv`
- `schedule_hill_climbing.csv`
- `schedule_simulated_annealing.csv`
- `algorithm_comparison.csv`

## Algoritmi

Implementirana su tri pristupa:

1. **Greedy baseline** - konstruktivno pravi validan raspored, rasporedjujuci prvo ispite sa vecim brojem i tezinom konflikata.
2. **Hill Climbing** - polazi od greedy resenja i prihvata samo pojedinacne poteze koji smanjuju ukupnu cenu.
3. **Simulated Annealing** - polazi od greedy resenja i moze povremeno prihvatiti losiji potez radi izlaska iz lokalnog optimuma.

Sva tri algoritma koriste istu evaluaciju hard i soft ogranicenja.

## Zahtevi i arhitektura

Detaljan opis problema, prostora stanja, ogranicenja, algoritama, arhitekture i funkcionalnih zahteva nalazi se u fajlu:

```bash
project_requirements.txt
```

Glavni moduli su:

- `src/data_loader.py` - ucitavanje i validacija CSV podataka
- `src/problem_definition.py` - periodi, matrica konflikata i sazetak problema
- `src/evaluation.py` - evaluacija rasporeda
- `src/algorithms.py` - algoritmi rasporedjivanja
- `src/schedule_generator.py` - generisanje obradjenih CSV izlaza
- `app/streamlit_app.py` - opcioni Streamlit prikaz rezultata

Core deo projekta koristi samo Python standardnu biblioteku. Dodatne biblioteke su potrebne samo za Streamlit aplikaciju i pokretanje testova kroz `pytest`, ako se ne koristi `unittest`.

## Instalacija

Preporuceno je koristiti virtuelno okruzenje:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Ako se pokrecu samo core skripte i `unittest`, dodatne biblioteke nisu neophodne.

## Korisne komande

Pokretanje generisanja raw podataka:

```bash
python3 src/generate_dataset.py
```

Pokretanje generisanja obradjenih izlaza i rasporeda:

```bash
python3 src/schedule_generator.py
```

Pokretanje unit testova standardnom bibliotekom:

```bash
python3 -m unittest discover -s tests -v
```

Opciono pokretanje testova kroz `pytest`:

```bash
pytest
```

Provera sintakse modula:

```bash
python3 -m compileall src tests app
```

Pokretanje notebook fajlova, ako je Jupyter instaliran lokalno:

```bash
jupyter notebook notebooks/
```

Notebook fajlovi koriste standardnu biblioteku i projektne module. Nisu potrebni `pandas` i `matplotlib`.

Pokretanje Streamlit aplikacije:

```bash
streamlit run app/streamlit_app.py
```

U aplikaciji je moguce regenerisati izlaze i pregledati metrike algoritama i izabrani raspored.

## Struktura projekta

```text
project/
├── AGENTS.md
├── README.md
├── project_requirements.txt
├── requirements.txt
├── app/
│   └── streamlit_app.py
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── aktivnost_2_skup_podataka.ipynb
│   ├── aktivnost_3_eda_i_priprema.ipynb
│   ├── aktivnost_4_prvi_algoritam.ipynb
│   ├── aktivnost_5_evaluacija.ipynb
│   └── finalni_tok_rada.ipynb
├── reports/
│   ├── aktivnost_2_skup_podataka_draft.md
│   ├── aktivnost_3_eda_i_priprema.md
│   ├── aktivnost_4_prvi_algoritam.md
│   ├── aktivnost_5_evaluacija.md
│   └── final_validation_checklist.md
├── src/
│   ├── algorithms.py
│   ├── data_loader.py
│   ├── evaluation.py
│   ├── generate_dataset.py
│   ├── problem_definition.py
│   └── schedule_generator.py
└── tests/
```

## Trenutni rezultat

Nakon pokretanja `python3 src/schedule_generator.py`, sistem generise tri rasporeda i fajl za poredjenje algoritama. U validacionom skupu svi algoritmi rasporedjuju svih 50 ispita bez hard prekrsaja.

Najbolju ukupnu cenu u trenutnoj konfiguraciji ima Hill Climbing.
