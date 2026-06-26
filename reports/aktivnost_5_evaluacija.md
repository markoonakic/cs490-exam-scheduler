# Aktivnost 5 - Evaluacija i dodatni algoritam

## Osnovne informacije

- Predmet: CS490 - Projekat primene vestacke inteligencije
- Tema projekta: Inteligentni sistem za generisanje rasporeda ispita primenom algoritama pretrazivanja i optimizacije
- Student: Marko Nakic
- Datum: 14. jun 2026.

## 1. Cilj aktivnosti

Cilj ove aktivnosti je uvodjenje dodatnog algoritma i poredjenje rezultata vise pristupa za generisanje rasporeda ispita.

U prethodnoj aktivnosti korisceni su greedy baseline i Hill Climbing. U ovoj aktivnosti dodat je Simulated Annealing, koji omogucava povremeno prihvatanje losijih lokalnih poteza radi izlaska iz lokalnog optimuma.

## 2. Algoritmi koji se porede

### 2.1. Greedy baseline

Greedy algoritam konstruktivno pravi raspored. Ispiti sa vecim brojem i tezinom konflikata rasporedjuju se ranije, a za svaki ispit bira se validan termin i ucionica sa najmanjom lokalnom soft kaznom.

### 2.2. Hill Climbing

Hill Climbing koristi greedy raspored kao pocetno stanje. Zatim pokusava pojedinacna pomeranja ispita. Potez se prihvata samo ako smanjuje ukupnu cenu rasporeda.

### 2.3. Simulated Annealing

Simulated Annealing takodje polazi od greedy rasporeda, ali u toku pretrage moze prihvatiti i losiji potez. Verovatnoca prihvatanja losijeg poteza zavisi od temperature, koja se postepeno smanjuje.

Ovaj pristup smanjuje rizik da algoritam ostane zaglavljen u prvom lokalnom optimumu. U implementaciji se koriste fiksno seme `42`, maksimalan broj iteracija i deterministicka procedura evaluacije, pa su rezultati reproduktivni.

## 3. Metrike evaluacije

Evaluacija se radi funkcijom `evaluate_schedule` iz modula `src/evaluation.py`. Koriscene su sledece metrike:

| Metrika | Znacenje |
| --- | --- |
| `scheduled_exam_count` | broj rasporedjenih ispita |
| `missing_exam_count` | broj ispita bez dodele |
| `student_conflicts` | broj konflikata gde student ima dva ispita u istom terminu |
| `room_conflicts` | broj preklapanja iste ucionice u istom terminu |
| `capacity_violations` | broj ispita u ucionici sa nedovoljnim kapacitetom |
| `proximity_penalty` | kazna za ispite istih studenata u bliskim terminima |
| `same_day_penalty` | kazna za vise ispita istog dana |
| `back_to_back_penalty` | pomocna metrika za uzastopne termine |
| `average_room_utilization` | prosecna popunjenost dodeljenih ucionica |
| `total_cost` | ukupna cena koja se koristi za optimizaciju |

Hard prekrsaji imaju vrlo veliku kaznu, tako da se validnost rasporeda tretira kao prioritet u odnosu na soft kriterijume.

## 4. Rezultati poredjenja

Rezultati su sacuvani u fajlu `data/processed/algorithm_comparison.csv`.

| Algoritam | Rasporedjenih ispita | Hard prekrsaji | Proximity | Same-day | Back-to-back | Prosecna popunjenost | Ukupna cena |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Greedy | 50 | 0 | 1268 | 326 | 780 | 0.906547 | 1594 |
| Hill Climbing | 50 | 0 | 1189 | 323 | 715 | 0.818079 | 1512 |
| Simulated Annealing | 50 | 0 | 1211 | 325 | 705 | 0.628607 | 1536 |

Sva tri algoritma su pronasla validan raspored bez hard prekrsaja. Najbolju ukupnu cenu u trenutnom skupu podataka ima Hill Climbing sa cenom 1512. Simulated Annealing je bolji od greedy baseline pristupa, ali je u ovoj konfiguraciji malo losiji od Hill Climbing pristupa prema glavnoj metrici `total_cost`.

## 5. Tumacenje rezultata

Hill Climbing je smanjio proximity i same-day kazne u odnosu na greedy baseline, pa je dobio najbolju ukupnu cenu. To pokazuje da lokalna optimizacija ima direktnu korist kada postoji validan pocetni raspored.

Simulated Annealing je smanjio back-to-back kaznu u odnosu na oba prethodna pristupa, ali ukupna cena ostaje veca od Hill Climbing rezultata zato sto glavna funkcija cilja trenutno ukljucuje proximity i same-day kaznu, dok se back-to-back metrika koristi kao dodatni pokazatelj kvaliteta.

Prosecna popunjenost ucionica kod Simulated Annealing pristupa je niza, sto znaci da algoritam cesce koristi vece sale. To moze biti prihvatljivo ako je cilj fleksibilnost rasporeda, ali nije idealno ako je cilj maksimalna efikasnost prostora.

## 6. Trenutni status projekta

Do ove faze su realizovane sledece komponente:

- generisanje sintetickog skupa podataka
- validacija seme i referenci u podacima
- definicija perioda, konflikata i pomocnih sazetaka
- greedy baseline algoritam
- Hill Climbing algoritam
- Simulated Annealing algoritam
- evaluacija hard i soft ogranicenja
- CSV izlazi za rasporede i poredjenje algoritama
- unit testovi za podatke, konflikte, evaluaciju, algoritme i generisanje izlaza
- prateci izvestaji i notebook prilozi

## 7. Zakljucak

Projekat trenutno ispunjava osnovni cilj: sistem generise validan raspored ispita, proverava hard ogranicenja i poredi vise algoritama prema definisanim metrikama.

Najbolji rezultat u trenutnoj konfiguraciji ima Hill Climbing. Simulated Annealing ostaje koristan dodatni algoritam jer uvodi drugaciji nacin pretrage i moze dati bolje rezultate u drugim parametrizacijama ili na vecem skupu podataka.
