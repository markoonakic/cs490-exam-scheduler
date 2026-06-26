# Aktivnost 3 - EDA i priprema podataka

## Osnovne informacije

- Predmet: CS490 - Projekat primene vestacke inteligencije
- Tema projekta: Inteligentni sistem za generisanje rasporeda ispita primenom algoritama pretrazivanja i optimizacije
- Student: Marko Nakic
- Datum: 14. jun 2026.

## 1. Cilj aktivnosti

Cilj ove aktivnosti je eksplorativna analiza pripremljenog skupa podataka i priprema struktura koje su potrebne za algoritme rasporedjivanja. Aktivnost se oslanja na sinteticki skup podataka iz Aktivnosti 2 i na obradjene izlaze generisane skriptom `src/schedule_generator.py`.

Posebno su analizirani:

- broj ispita, studenata, prijava i ucionica
- opterecenje po ispitu i po studentu
- kapaciteti ucionica
- matrica konflikata izmedju ispita
- priprema podataka za model rasporedjivanja

## 2. Pregled skupa podataka

Ulazni podaci se nalaze u direktorijumu `data/raw/`.

| Entitet | Fajl | Broj redova |
| --- | --- | ---: |
| Ispiti | `exams.csv` | 50 |
| Studenti | `students.csv` | 180 |
| Prijave ispita | `student_exam_registrations.csv` | 1028 |
| Ucionice | `rooms.csv` | 10 |

Raspodela ispita po godinama studija je uravnotezena: prva i treca godina imaju po 12 ispita, dok druga i cetvrta godina imaju po 13 ispita. Studenti su ravnomerno rasporedjeni po godinama, po 45 studenata na svakoj godini.

Trajanje ispita je rasporedjeno na tri vrednosti: 90, 120 i 150 minuta. Najcesce trajanje je 120 minuta, sto odgovara standardnom modelu ispitnog termina.

## 3. Opterecenje ispita i studenata

Na osnovu prijava ispita dobijeni su sledeci pokazatelji:

| Metrika | Vrednost |
| --- | ---: |
| Minimalan broj prijava po ispitu | 13 |
| Maksimalan broj prijava po ispitu | 29 |
| Prosecan broj prijava po ispitu | 20.56 |
| Minimalan broj prijava po studentu | 4 |
| Maksimalan broj prijava po studentu | 8 |
| Prosecan broj prijava po studentu | 5.71 |

Ovi rezultati pokazuju da skup podataka nije trivijalan: svaki student ima vise ispita, a svaki ispit ima dovoljan broj prijavljenih studenata da ogranicenja kapaciteta i konflikata budu relevantna.

## 4. Analiza ucionica

U skupu postoji 10 ucionica. Kapaciteti se krecu od 20 do 120 mesta, a ukupan zbir kapaciteta svih ucionica iznosi 438 mesta po terminu.

| Pokazatelj | Vrednost |
| --- | ---: |
| Broj ucionica | 10 |
| Minimalan kapacitet | 20 |
| Maksimalan kapacitet | 120 |
| Ukupan kapacitet po terminu | 438 |
| Ucionice sa racunarima | 4 |
| Ucionice bez racunara | 6 |

Za trenutni model najvazniji atribut ucionice je `capacity`. Atribut `has_computers` je sacuvan u podacima i moze biti iskoriscen u kasnijem prosirenju ako se uvedu ispiti koji zahtevaju racunare.

## 5. Matrica konflikata

Matrica konflikata je izvedena iz prijava ispita. Vrednost u celiji matrice predstavlja broj studenata koji su prijavili oba ispita. Ako je vrednost veca od nule, ta dva ispita ne smeju biti zakazana u istom terminu.

Za 50 ispita postoji 1225 jedinstvenih parova ispita. Od toga 634 para imaju konflikt, a 591 par nema zajednickih studenata. Ukupna tezina pozitivnih konflikata iznosi 2534, dok je prosecna tezina pozitivnog konflikta 4.00 studenta.

Najveci pojedinacni konflikt ima vrednost 14. Najizrazeniji parovi konflikata su:

| Broj zajednickih studenata | Ispit 1 | Ispit 2 |
| ---: | --- | --- |
| 14 | EX030 / CS305 | EX036 / CS311 |
| 13 | EX027 / CS302 | EX033 / CS308 |
| 13 | EX007 / CS107 | EX012 / CS112 |
| 12 | EX030 / CS305 | EX033 / CS308 |
| 12 | EX027 / CS302 | EX030 / CS305 |
| 12 | EX004 / CS104 | EX011 / CS111 |
| 11 | EX040 / CS403 | EX043 / CS406 |
| 11 | EX032 / CS307 | EX036 / CS311 |
| 11 | EX032 / CS307 | EX035 / CS310 |
| 11 | EX030 / CS305 | EX035 / CS310 |

Najoptereceniji ispiti po ukupnoj tezini konflikata su:

| Ispit | Sifra | Broj prijava | Broj konfliktnih ispita | Ukupna tezina konflikata |
| --- | --- | ---: | ---: | ---: |
| EX030 | CS305 | 29 | 35 | 155 |
| EX027 | CS302 | 27 | 36 | 147 |
| EX033 | CS308 | 29 | 32 | 140 |
| EX017 | CS205 | 27 | 32 | 136 |
| EX036 | CS311 | 24 | 34 | 133 |

Ovi ispiti imaju najveci uticaj na raspored i zato se u heuristici rasporedjuju ranije.

## 6. Priprema podataka za model

Priprema podataka je realizovana kroz sledece korake:

1. `src/data_loader.py` ucitava raw CSV fajlove i proverava semu, jedinstvenost identifikatora, reference i kapacitete ucionica.
2. `src/problem_definition.py` formira period model od 5 dana i 4 termina dnevno, ukupno 20 termina.
3. Iz prijava se gradi mapa student - ispiti i ispit - studenti.
4. Na osnovu tih mapa gradi se simetricna matrica konflikata sa nulama na dijagonali.
5. Za svaki ispit racuna se broj prijavljenih studenata, broj konfliktnih ispita i ukupna tezina konflikata.
6. Za svakog studenta racuna se broj prijavljenih ispita.
7. Obradjeni rezultati se upisuju u `data/processed/`.

Glavni obradjeni fajlovi su:

| Fajl | Namena |
| --- | --- |
| `conflict_matrix.csv` | matrica konflikata izmedju ispita |
| `exam_summary.csv` | sazetak po ispitu za analizu i heuristiku |
| `student_load_summary.csv` | sazetak opterecenja po studentu |
| `algorithm_comparison.csv` | metrika poredjenja algoritama |
| `schedule_greedy.csv` | raspored dobijen greedy metodom |
| `schedule_hill_climbing.csv` | raspored dobijen Hill Climbing metodom |
| `schedule_simulated_annealing.csv` | raspored dobijen Simulated Annealing metodom |

## 7. Zakljucak

EDA pokazuje da je skup podataka pogodan za problem rasporedjivanja ispita. Postoje dovoljno jaki konflikti izmedju ispita, opterecenje studenata je raznovrsno, a kapaciteti ucionica uvode realno hard ogranicenje.

Pripremljeni podaci omogucavaju da se problem posmatra kao pretrazivanje prostora stanja u kome svaki ispit mora dobiti termin i ucionicu, uz postovanje studentskih konflikata, konflikata prostorija i kapaciteta.
