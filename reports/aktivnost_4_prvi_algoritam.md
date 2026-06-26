# Aktivnost 4 - Prvi algoritam i osnovni rezultat

## Osnovne informacije

- Predmet: CS490 - Projekat primene vestacke inteligencije
- Tema projekta: Inteligentni sistem za generisanje rasporeda ispita primenom algoritama pretrazivanja i optimizacije
- Student: Marko Nakic
- Datum: 14. jun 2026.

## 1. Cilj aktivnosti

Cilj ove aktivnosti je implementacija prve verzije algoritamskog resenja za generisanje rasporeda ispita. Kao osnovna verzija modela koriscena su dva povezana koraka:

1. greedy baseline koji konstruktivno pravi pocetni validan raspored
2. Hill Climbing koji pokusava da popravi pocetno resenje lokalnim izmenama

Ovakav pristup je pogodan za prvu verziju zato sto prvo obezbedjuje raspored bez hard prekrsaja, a zatim optimizuje soft kriterijume.

## 2. Model problema

Jedno stanje u prostoru pretrage predstavlja kompletan ili delimican raspored ispita. Za svaki ispit cuva se:

- `exam_id`
- `period_id`
- dan i termin u okviru dana
- `room_id`
- kapacitet izabrane ucionice

Period model ima 5 dana i 4 termina dnevno, ukupno 20 termina. Svaki ispit treba da bude rasporedjen u tacno jedan termin i jednu ucionicu.

Hard ogranicenja su:

- svaki ispit mora biti rasporedjen
- dva ispita sa zajednickim studentima ne smeju biti u istom terminu
- jedna ucionica ne sme biti dodeljena za dva ispita u istom terminu
- broj prijavljenih studenata ne sme premasiti kapacitet ucionice
- termin i ucionica moraju postojati u modelu

Soft kriterijumi su:

- smanjenje bliskih ispita za iste studente
- smanjenje ispita istog dana za iste studente
- pracenje back-to-back opterecenja
- racionalno koriscenje kapaciteta ucionica

## 3. Greedy baseline

Greedy algoritam radi deterministicki. Ispiti se najpre sortiraju prema tezini za rasporedjivanje:

1. veci broj konfliktnih ispita
2. veca ukupna tezina konflikata
3. veci broj prijavljenih studenata
4. identifikator ispita kao stabilan kriterijum

Za svaki ispit algoritam prolazi kroz dostupne termine i ucionice i bira prvu najbolju dodelu koja ne krsi hard ogranicenja. Pri izboru se koristi jednostavna heuristika koja daje prednost manjoj soft kazni i manjem neiskoriscenom prostoru u ucionici.

Ovaj korak daje potpun i validan raspored, pa predstavlja sigurnu pocetnu tacku za optimizaciju.

## 4. Hill Climbing

Hill Climbing pocinje od greedy rasporeda. U svakoj iteraciji pokusava se pomeranje jednog ispita u drugi validan termin i drugu validnu ucionicu. Promena se prihvata samo ako smanjuje ukupnu cenu rasporeda.

Ukupna cena se racuna kao:

- velika kazna za hard prekrsaje
- plus kazna za bliske ispite
- plus kazna za ispite istog dana

Posto se prihvataju samo bolja resenja, algoritam ne pogorsava pocetni raspored. Za reproduktivnost se koristi fiksno seme `42`.

## 5. Rezultati

Rezultati su generisani skriptom `src/schedule_generator.py` i upisani u `data/processed/algorithm_comparison.csv`.

| Algoritam | Rasporedjenih ispita | Hard prekrsaji | Proximity kazna | Same-day kazna | Ukupna cena |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greedy baseline | 50 | 0 | 1268 | 326 | 1594 |
| Hill Climbing | 50 | 0 | 1189 | 323 | 1512 |

Hill Climbing je zadrzao validnost rasporeda i smanjio ukupnu cenu sa 1594 na 1512. To je poboljsanje od 82 poena, odnosno oko 5.14% u odnosu na greedy baseline.

Primer nekoliko dodela iz Hill Climbing rasporeda:

| Ispit | Predmet | Termin | Dan | Slot | Ucionica | Broj studenata | Kapacitet |
| --- | --- | --- | --- | ---: | --- | ---: | ---: |
| EX001 | Uvod u programiranje | P09 | Wednesday | 1 | Laboratorija D1 | 21 | 22 |
| EX002 | Matematika 1 | P08 | Tuesday | 4 | Laboratorija D2 | 19 | 20 |
| EX003 | Matematika 2 | P16 | Thursday | 4 | Racunarski kabinet A1 | 23 | 24 |
| EX004 | Diskretne strukture | P01 | Monday | 1 | Racunarski kabinet A1 | 23 | 24 |
| EX005 | Osnove informacionih sistema | P05 | Tuesday | 1 | Racunarski kabinet A1 | 23 | 24 |

## 6. Provera validnosti

Za oba algoritma dobijeni su sledeci rezultati hard ogranicenja:

- `missing_exam_count = 0`
- `invalid_period_count = 0`
- `invalid_room_count = 0`
- `student_conflicts = 0`
- `room_conflicts = 0`
- `capacity_violations = 0`

To znaci da su svi ispiti rasporedjeni, da nema konflikata kod studenata, da nema preklapanja ucionica i da nijedan ispit nije smesten u ucionicu sa nedovoljnim kapacitetom.

## 7. Zakljucak

Prva verzija algoritamskog resenja je uspesno formirana. Greedy baseline obezbedjuje brzo konstruktivno resenje, a Hill Climbing poboljsava soft kriterijume bez narusavanja hard ogranicenja.

Ovaj rezultat predstavlja osnovu za Aktivnost 5, gde se uvodi dodatni algoritam Simulated Annealing i vrsi poredjenje vise pristupa.
