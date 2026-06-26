# Aktivnost 2 - Skup podataka

## Osnovne informacije

- Predmet: CS490 - Projekat primene vestacke inteligencije
- Tema projekta: Inteligentni sistem za generisanje rasporeda ispita primenom algoritama pretrazivanja i optimizacije
- Student: Marko Nakic
- Datum: 06. april 2026.

## 1. Skup podataka

Za potrebe projekta pripremljen je sinteticki skup podataka organizovan kroz cetiri CSV fajla:

| Fajl                             | Namena                                       | Broj redova |
| -------------------------------- | -------------------------------------------- | ----------: |
| `exams.csv`                      | Spisak ispita                                |          50 |
| `students.csv`                   | Spisak studenata                             |         180 |
| `student_exam_registrations.csv` | Veza izmedju studenata i prijavljenih ispita |        1028 |
| `rooms.csv`                      | Spisak ucionica i kapaciteti                 |          10 |

Skup podataka je pripremljen tako da odgovara zadatim parametrima teme projekta:

- 50 ispita
- 10 ucionica
- 100 do 300 studenata
- mogucnost kasnijeg formiranja rasporeda kroz 5 dana i 4 termina dnevno

## 2. Opis podataka

### 2.1. Ispiti

Fajl `exams.csv` sadrzi osnovne informacije o ispitima koji ulaze u proces rasporedjivanja:

- `exam_id` - jedinstveni identifikator ispita
- `course_code` - sifra predmeta
- `course_name` - naziv predmeta
- `study_year` - godina studija kojoj predmet primarno pripada
- `semester` - semestar
- `exam_duration_minutes` - trajanje ispita u minutima

Ovaj fajl predstavlja osnovu za definisanje cvorova problema rasporedjivanja.

### 2.2. Studenti

Fajl `students.csv` sadrzi:

- `student_id` - jedinstveni identifikator studenta
- `index_number` - broj indeksa
- `study_year` - trenutna godina studija
- `enrollment_year` - godina upisa

Studenti su rasporedjeni po godinama studija tako da skup podataka bude dovoljno raznovrstan za generisanje realnih konflikata izmedju ispita.

### 2.3. Prijave ispita

Fajl `student_exam_registrations.csv` povezuje studente i ispite:

- `registration_id` - jedinstveni identifikator prijave
- `student_id` - identifikator studenta
- `exam_id` - identifikator prijavljenog ispita
- `attempt_no` - broj izlaska

Ovaj fajl je kljucan za kasniji deo projekta, jer na osnovu njega nastaju konflikti izmedju ispita koje polazu isti studenti.

### 2.4. Ucionice

Fajl `rooms.csv` sadrzi:

- `room_id` - jedinstveni identifikator ucionice
- `room_name` - naziv ucionice
- `capacity` - kapacitet ucionice
- `has_computers` - indikator da li prostorija poseduje racunare

Kapaciteti ucionica ce u narednim fazama projekta biti korisceni kao jedno od osnovnih ogranicenja sistema.

## 3. Osnovna struktura podataka

Skup podataka ima relacijsku strukturu sa cetiri osnovna entiteta:

1. `Ispit`
   Svaki ispit ima svoj identifikator i opisne atribute.

2. `Student`
   Svaki student ima svoj identifikator i pripada odredjenoj godini studija.

3. `Prijava ispita`
   Svaka prijava predstavlja vezu izmedju jednog studenta i jednog ispita.

4. `Ucionica`
   Svaka ucionica ima identifikator i kapacitet.

Veze u skupu podataka:

- jedan student moze imati vise prijava ispita
- jedan ispit moze imati vise prijavljenih studenata
- veza student - ispit modelovana je kroz poseban fajl `student_exam_registrations.csv`
- ucionice su odvojene od ispita i bice koriscene u fazi generisanja rasporeda

Internom proverom generisanog skupa podataka dobijene su sledece karakteristike:

- svaki ispit ima najmanje 13 i najvise 29 prijava
- svaki student ima najmanje 4 i najvise 8 prijavljenih ispita
- prosecno opterecenje po ispitu iznosi 20.56 prijava
- prosecno opterecenje po studentu iznosi 5.71 prijava

Ovakva struktura je pogodna za kasnije modelovanje konflikata izmedju ispita, proveru ogranicenja i primenu algoritama optimizacije.

## 4. Nacin generisanja podataka

Podaci nisu preuzeti iz spoljnog izvora, vec su sinteticki generisani namenski za ovu temu projekta.

Generisanje je realizovano pomocu Python skripte , uz upotrebu fiksnog semena (`seed = 42`) radi reproduktivnosti rezultata. Tok generisanja je sledeci:

1. formiran je katalog od 50 ispita rasporedjenih po godinama studija
2. generisano je 180 studenata rasporedjenih kroz cetiri godine studija
3. generisano je 10 ucionica sa razlicitim kapacitetima
4. svakom studentu su dodeljene prijave ispita, pretezno iz njegove godine studija, uz manji broj prenetih ispita iz prethodne godine
5. dodatno je provereno da svaki ispit ima makar dovoljan broj prijava kako bi bio relevantan za kasniju fazu rasporedjivanja

Prilikom generisanja postovana su sledeca pravila kvaliteta:

- nema duplih prijava istog studenta za isti ispit
- svaka prijava referencira postojeci ispit i postojeceg studenta
- svi identifikatori su jedinstveni
- svi trazeni entiteti za temu projekta su prisutni

## 5. Notebook Prilog

Uz izvestaj je pripremljen i notebook.

Notebook prikazuje:

- ucitavanje svih CSV fajlova
- broj redova po fajlu
- pregled kolona
- primere prvih redova iz svakog dela skupa podataka
