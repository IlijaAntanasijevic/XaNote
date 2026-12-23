# Plan: beleške i izmena vežbi tokom treninga

**Status: plan.** Ništa od ovoga nije urađeno. Datum: 22.12.2026.

Plan je pisan za kod posle redizajna, koji je spojen u `v1` (`SessionActive.jsx` prikazuje jednu po jednu vežbu, bez `ExerciseCard`).

## Šta se dobija

| # | Funkcija | Faza |
|---|---|---|
| 1 | Beleška za ceo trening, preko ikonice | 1 |
| 2 | Beleška za svaku vežbu, preko ikonice | 1 |
| 3 | Brže učitavanje treninga: forma se pojavi odmah popunjena | 2 |
| 4 | „Last time" po vežbi, iz bilo kog treninga | 2 |
| 5 | Dodavanje i zamena vežbe tokom treninga, bez gubitka serija | 3 |
| 6 | Pravljenje nove vežbe usred treninga | 3 |
| 7 | Preskakanje vežbe za taj dan, bez brisanja iz template-a | 3b |
| 8 | Čuvanje izmenjenog spiska kao novi ili postojeći template | 4 |
| 9 | Vreme od poslednje serije | 5 |

## Donete odluke

- **Beleška na vežbi važi samo za taj trening.** Vidi se tokom treninga i kasnije u istoriji. Sledeći put se ne prikazuje.
- **Template se nudi na kraju, u prozoru Finish**, i to samo ako se spisak vežbi razlikuje od template-a. Može da se napravi novi, da se ažurira postojeći ili da se preskoči.
- **Vežba sa unetim serijama ne može da se zameni.** Tada se nova vežba dodaje, a stara ostaje sa svojim serijama.

## Zašto se serije ne gube

Trening već ima svoju kopiju spiska vežbi (`session_exercises`), odvojenu od template-a. Serije su vezane za tu kopiju. Zato novi template nije potreban da bi se vežba dodala ili zamenila: menja se samo kopija u treningu, a template se dira tek ako to izabereš u Finish.

Pravila koja to čuvaju:

- Server odbija zamenu vežbe koja ima serije. Skriveno dugme na FE nije dovoljno.
- FE posle dodavanja ili zamene menja samo tu vežbu u stanju. Ne učitava ceo trening ponovo i ne dira `setsByExercise` ostalih vežbi.
- Nijedan novi endpoint ne briše redove iz `session_exercises`, jer bi baza sa njima obrisala i serije (`ON DELETE CASCADE`).

---

## Faza 0: priprema

1. ~~Spojiti `redizajn`.~~ Urađeno. Grane i redosled rada su u `VODIC_IMPLEMENTACIJE.md`.
2. ~~Proveriti pravu bazu.~~ Urađeno 22.12.2026: tabele i RLS pravila odgovaraju planu, nova pravila nisu potrebna. Kolone `notes` još ne postoje.
3. Pokrenuti BE testove i zabeležiti koji prolaze pre izmena.

Redosled puštanja za svaku fazu: **baza, pa BE, pa FE**.

---

## Faza 1: beleške

### Baza

Nova migracija `backend/migrations/008_notes.sql`, i ista u `supabase/migrations/` (kao kod 007):

```sql
ALTER TABLE workout_sessions ADD COLUMN IF NOT EXISTS notes TEXT;
ALTER TABLE session_exercises ADD COLUMN IF NOT EXISTS notes TEXT;
```

Nova RLS pravila nisu potrebna. Postojeća važe za ceo red.

### BE

- `schemas.py`: `notes: Optional[str] = Field(None, max_length=1000)` u `WorkoutSessionUpdate`. Nova mala šema `SessionExerciseEdit` sa opcionim `notes` i `exercise_id` (`exercise_id` se koristi u fazi 3).
- `PUT /api/sessions/{id}` već postoji, ali `update_session` sada upisuje samo status. Dodati upis beleške. Prazan tekst briše belešku, a izostavljeno polje je ne dira.
- Novi `PUT /api/sessions/{id}/exercises/{session_exercise_id}`. Proverava da trening pripada korisniku i da vežba pripada tom treningu, inače 404.
- Čitanje ne traži izmene: `get_session_with_exercises` već uzima `*` iz obe tabele.

### FE

- Nova komponenta `NoteButton.jsx`, koristi se na oba mesta. Sadrži ikonicu i prozor sa `textarea`, `Save` i `Cancel`.
  - Ikonica je inline SVG. Projekat nema biblioteku ikonica i zbog jedne je ne treba uvoditi.
  - Dodirna površina je najmanje 44 px. Kad beleška postoji, ikonica je popunjena, a `aria-label` je „Edit note" umesto „Add note".
  - Tekst beleške se ne ispisuje na ekranu za trening, da `Log set` ostane vidljiv bez skrolovanja.
  - Klik van prozora ga ne zatvara, da se tekst ne izgubi slučajno. Ako čuvanje ne uspe, prozor i tekst ostaju.
- `SessionActive.jsx`: jedna ikonica u zaglavlju pored `Finish` (trening), druga pored naziva vežbe. Dugme je `type="button"`, a prozor stoji van `<form className="set-form">`.
- `sessionService.js`: `updateExercise(sessionId, sessionExerciseId, data)`. Za belešku treninga koristi se postojeći `update`.
- `SessionDetail.jsx`: beleška treninga ispod datuma, beleška vežbe ispod njenih serija, uz `white-space: pre-wrap`.

### Testovi i provera

- BE: upis i brisanje beleške, izostavljeno polje ne dira staru vrednost, tuđa vežba vraća 404, više od 1000 znakova vraća 422.
- Ručno: upisati obe beleške, osvežiti stranu, završiti trening, videti ih u istoriji.

---

## Faza 2: brže učitavanje i „last time" po vežbi

Ne zavisi od faze 1 i ne menja bazu, pa može da se uradi i prva. Mora pre faze 3.

### Problem

Kad se otvori aktivan trening, prvo stoji „Loading…", pa se pojavi forma, a predložena težina, ponavljanja i red „Last" stignu tek kasnije. FE šalje tri zahteva jedan za drugim, a svaki pravi više poziva ka Supabase:

| Zahtev | Pozivi ka Supabase | Šta korisnik vidi |
|---|---|---|
| `GET /api/sessions` (svi treninzi, samo da se nađe aktivni) | provera tokena, svi treninzi | „Loading…" |
| `GET /api/sessions/{id}` | provera tokena, trening | „Loading…" |
| `GET /api/progress/template/{id}/last-workout` | provera tokena, svi završeni treninzi, vežbe, serije | nepopunjena forma |

To je 8 uzastopnih poziva. U logovima baze od 22.12.2026. većina traje oko 0,3 s, a celo učitavanje oko 3 s. Od toga forma čeka podatke oko 1,6 do 2 s.

Nije samo stvar izgleda: dok podaci ne stignu, forma već prima unos, a predloženi brojevi mogu da se promene baš kad korisnik krene da pritisne `Log set`.

### Rešenje

Jedan zahtev koji vraća sve što ekran treba. „Loading…" ostaje, ali kraće, a forma se pojavi odmah popunjena.

| | Sada | Posle |
|---|---|---|
| Zahtevi iz browsera | 3 | 1 |
| Uzastopni pozivi ka Supabase | 8 | 3 |
| Do popunjene forme | oko 3 s | oko 1 s (procena, izmeriti posle izmene) |

### BE

- Koristi se postojeći `GET /api/sessions/active`, koji FE sada ne poziva.
- Aktivan trening se čita jednim upitom, zajedno sa vežbama i serijama, umesto sadašnja dva.
- Svaka vežba dobija `last_sets`: serije iz poslednjeg završenog treninga u kome je rađena, **iz bilo kog template-a**. Jedan upit za sve vežbe, nad `session_exercises` sa `workout_sessions!inner` (samo `completed`, samo taj korisnik) i `exercise_sets`, najnoviji prvi. Uzima se prvi red koji ima serije.
- `POST /api/sessions` (početak treninga) vraća isti oblik, da i nov trening krene popunjen.
- Ako upit za `last_sets` pukne, trening se i dalje vraća, samo bez tog polja. Predlozi ne smeju da spreče trening.
- **Paziti:** `get_session_with_exercises` svaku grešku pretvara u „nema treninga". Ovde bi to pri prekidu veze prikazalo izbor template-a umesto aktivnog treninga. Upit za aktivan trening zato ne sme da proguta grešku: `null` znači samo da treninga stvarno nema.
- Ukloniti `SessionService.get_previous_session_data`. Nigde se ne poziva, a radi slično sa zasebnim upitima za svaki trening.

### FE

- `sessionService.getActive()` zamenjuje `getAll` i `getById` u `SessionsPage.jsx`. Prikaz greške i `Try again` ostaju.
- `SessionActive.jsx`: `lastSets` se čita iz `current.last_sets`. Brišu se stanje `previousWorkout`, njegov `useEffect` i `getLastTemplateWorkout`. `suggestSet` se ne menja.
- „No sets last time" se prikazuje samo kad je `last_sets` prazan niz, a ne kad polje nedostaje.

### Zašto ne drugačije

- **Samo duži „Loading…"** (čekati sva tri zahteva) rešava skakanje forme, ali traje cele 3 s.
- **Slanje zahteva paralelno** pomaže malo: server obrađuje pozive ka bazi jedan po jedan, a drugi i treći zahtev traže ID iz prethodnog.
- **Čuvanje treninga u browseru** bi prikazalo ekran odmah, ali moglo bi da pokaže stare serije, pa bi korisnik istu seriju uneo dvaput.

### Ako i dalje bude sporo

Provera tokena je poseban poziv ka Supabase u svakom zahtevu, i pri unosu svake serije. Može da se radi na serveru, proverom potpisa tokena, bez tog poziva. To je izmena bezbednosnog koda, pa je raditi zasebno i tek ako merenje pokaže da treba.

### Testovi i provera

- BE: nema aktivnog treninga vraća `null`, greška baze vraća 500 a ne `null`, `last_sets` bira najnoviji završen trening, preskače otkazane i one bez serija, radi preko različitih template-a, greška u `last_sets` ne obara trening.
- Ručno: otvoriti aktivan trening i pokrenuti nov. U oba slučaja forma se pojavi popunjena i brojevi se posle ne menjaju. Uporediti trajanje sa sadašnjih oko 3 s.
- Ručno: vežba rađena u template-u A pokazuje „Last" i u template-u B.

### Naknadno

Stari `GET /api/progress/template/{id}/last-workout` obrisati tek kad je novi FE pušten, jer ga otvorene stare verzije još pozivaju.

---

## Faza 3: dodavanje i zamena vežbe

### BE

`POST /api/sessions/{id}/exercises` sa `{ "exercise_id": "..." }`:

- Trening mora biti aktivan, inače 400.
- Vežba mora pripadati korisniku, inače 404. Provera je obavezna: RLS nad `session_exercises` proverava samo vlasnika treninga, a ne i vlasnika vežbe.
- Upisuje se na kraj, sa `order_index` = najveći + 1.
- Ako je vežba već u treningu, vraća postojeću sa serijama umesto da pravi duplikat. Tako je ponovni pokušaj posle prekida veze bezbedan. Duplikat bi pokvario i grafikon, jer `get_exercise_progression_data` čuva samo jednu pojavu vežbe po treningu.
- Odgovor sadrži `exercises: {id, name}`, `exercise_sets` i `last_sets`, u istom obliku kao vežbe u treningu. Zato FE posle dodavanja ne šalje još jedan zahtev.

`PUT /api/sessions/{id}/exercises/{session_exercise_id}` iz faze 1, kad je poslat `exercise_id`:

- Iste provere aktivnog treninga i vlasnika vežbe.
- 409 ako vežba ima serije: „This exercise already has sets. Add a new one instead."
- 409 ako je nova vežba već u treningu.
- Menja `exercise_id` u istom redu, pa redosled ostaje isti. Upisana beleška se zadržava.
- Vraća vežbu u istom obliku kao `POST`, sa `last_sets` za novu vežbu.

### FE

- Nova komponenta `ExercisePicker.jsx`: prozor sa pretragom i spiskom iz `exerciseService.getAll()`. Vežbe koje su već u treningu se ne prikazuju. Pretraga je lokalna, bez poziva servera na svako slovo.
- Kad nema vežbe sa tačno tim imenom (bez razlike velikih i malih slova), na dnu stoji `Create "<tekst>"`. Pravi vežbu postojećim `exerciseService.create`, pa je odmah dodaje. Ako vežba već postoji u treningu, `Create` se ne nudi.
- `SessionActive.jsx`:
  - `exercises` prelazi iz konstante u stanje.
  - `Add exercise` je poslednji red spiska vežbi. Posle dodavanja se otvara nova vežba.
  - `Replace exercise` stoji kod trenutne vežbe samo dok ona nema serija.
  - Za novu vežbu odmah dodati ključ u `setsByExercise`. Bez toga ekran puca, jer čita `sets.length`.
- Radi i u treningu bez vežbi: poruka „This workout has no exercises." dobija isto dugme `Add exercise`.

### Testovi i provera

- BE: dodavanje na kraj, ponovljeno dodavanje ne pravi duplikat, tuđa vežba 404, zamena sa serijama 409 i serije ostaju, zamena bez serija čuva redosled, završen trening 400.
- Ručno, glavni scenario: uneti 3 serije, dodati vežbu, uneti seriju, zameniti neku praznu vežbu, osvežiti stranu. Sve 4 serije moraju biti tu, i na ekranu i u istoriji.

---

## Faza 3b: preskočena vežba

### Problem

Vežba je u template-u, ali je korisnik tog dana ne radi. Ne može da upiše 0 ponavljanja, ne može da je ukloni iz treninga, a ne želi da je obriše iz template-a. Dugme za sledeću vežbu se pojavi tek kad su sve serije unete, pa izgleda kao da mora nešto da upiše.

Trening zapravo već može da se završi bez tih serija, samo to nigde ne piše. Istorija onda pokaže „No sets". Stanje 23.12.2026: 39 takvih vežbi u 29 od 156 završenih treninga.

### Rešenje

**Vežba bez ijedne serije u završenom treningu je preskočena.** To se vidi iz podataka, pa ne treba ni nova kolona ni izmena servera.

- `SessionActive.jsx`: dugme `Skip` kod vežbe bez serija otvara sledeću vežbu. Ništa ne upisuje. Na poslednjoj vežbi ga nema, tu se ide na `Finish`.
- `SessionDetail.jsx`: vežba bez serija piše „Skipped" umesto „No sets".
- Stari treninzi zadržavaju „No sets". Pošto kolone nema, granica je datum početka treninga: jedna konstanta sa datumom izrade ove faze. Treninzi između izrade i puštanja u produkciju će zato pisati „Skipped", što je prihvatljivo.

### Posledice

| Gde | Šta se dešava sa preskočenom vežbom | Treba li izmena |
|---|---|---|
| Template | Ostaje u njemu, sledeći trening je opet ima | Ne |
| „Last" sledeći put | Prikazuje poslednji trening u kom je stvarno rađena | Ne, upit već traži samo vežbe sa serijama |
| Grafikon napretka | Taj dan se ne prikazuje, nema tačke sa nulom | Ne, `get_exercise_progression_data` preskače vežbe bez serija |
| Broj serija u Finish | Ne ulazi u zbir | Ne |
| Poređenje sa template-om (faza 4) | Ne računa se kao razlika, jer vežba ostaje u spisku treninga | Ne |
| Čuvanje template-a (faza 4) | Ulazi i u ažuriran i u nov template | Ne, već je tako predviđeno |
| Beleška na vežbi | Ostaje i vidi se u istoriji, pa tu može da stoji razlog | Ne |
| Zamena vežbe (faza 3) | I dalje moguća, jer nema serija | Ne |
| Osvežavanje strane | Otvara se poslednja vežba sa serijom, pa `Skip` treba ponovo pritisnuti | Ne, posledica izbora bez oznake |
| Predomislio se | Dodirne vežbu u spisku i unese seriju. Više nije preskočena | Ne |
| `GET /api/progress/summary` | Broji i preskočene vežbe kao rađene | Ne sada, FE ga ne poziva. Ispraviti ako se ikad prikaže |

### Zašto ne drugačije

- **Serija sa 0 ponavljanja:** baza je odbija (`reps > 0`), a pokvarila bi „Last" i grafikon.
- **Uklanjanje vežbe iz treninga:** ne bi ostao trag da je preskočena, a Finish bi pogrešno nudio izmenu template-a.
- **Kolona `skipped`:** korisnik je izabrao rad bez oznake tokom treninga.

### Testovi i provera

- FE, `utils.test.js`: vežba bez serija u novom treningu je preskočena, u starom nije, vežba sa serijom nikad nije.
- Ručno: preskočiti vežbu, završiti trening, videti „Skipped" u istoriji. Pokrenuti isti template: vežba je tu i „Last" pokazuje poslednje stvarne serije.

---

## Faza 4: template u prozoru Finish

Čuvanje koristi postojeće `templateService.create` i `templateService.update`.

- BE: upit za aktivan trening iz faze 2 već čita naziv template-a. U isti upit dodati i njegove `template_exercises(exercise_id, order_index)`, pa FE ima sa čime da poredi bez novog zahteva.
- Ako se redosled `exercise_id` u treningu razlikuje od template-a, Finish prikazuje: „Exercises differ from Push Day."
  - `Update Push Day` upisuje spisak iz treninga u postojeći template.
  - `Save as new template` otvara polje za naziv i `Save`. Pravila za naziv su ista kao u `TemplateForm` (2 do 100 znakova).
- Čuvanje template-a i završetak treninga su dva odvojena koraka. Posle uspeha umesto dugmadi piše „Template saved", pa ponovljen `Finish workout` ne pravi drugi template. Ako čuvanje template-a ne uspe, trening i dalje može da se završi.
- U template idu sve vežbe iz treninga, i one koje su danas preskočene.
- Završen trening ostaje vezan za template iz kog je pokrenut, pa u istoriji nosi njegov naziv. Posle faze 2 to ne utiče na „last time".
- Bez izmena, ili ako je template u međuvremenu obrisan, Finish izgleda kao sada.

**Rizik:** `set_template_exercises` prvo obriše stari spisak pa upiše novi, bez transakcije. Ako upis pukne, postojeći template ostaje prazan. To važi i za sadašnju izmenu template-a. Ponovni klik na `Update` ga popravlja, jer FE i dalje ima spisak, pa dugme mora ostati dostupno posle greške.

### Testovi i provera

- Poređenje spiskova izdvojiti u malu funkciju u `utils/` i pokriti u `utils.test.js`: isto, dodato, zamenjeno.
- Ručno: završiti trening sa sva tri izbora (novi, postojeći, preskočeno) i proveriti stranu Templates.

---

## Faza 5: vreme od poslednje serije

- BE: dodati `created_at` u izbor `exercise_sets` u `get_session_with_exercises`, da vreme preživi osvežavanje strane. Uskladiti `test_field_selection_compliance`, koji to polje navodi kao zabranjeno.
- FE: ekran za pauzu preko celog ekrana posle svakog `Log set` (vidi celinu 5 u vodiču). Koristi postojeći `ElapsedTime` sa najnovijim `created_at` od svih serija u treningu. Pre prve serije se ne prikazuje.
- Bez podešavanja, zvuka i obaveštenja. Ispravka serije ne vraća vreme na nulu.

Ručna provera: uneti seriju, osvežiti stranu, vreme nastavlja da teče.

---

## Van ovog plana

- **Arhiviranje vežbi.** Ostaje u `PREDLOG_BRISANJE_VEZBI.md`. Do tada ne brisati vežbe čija je istorija važna.
- **Uklanjanje vežbe iz treninga i promena redosleda.** Nije traženo. Pogrešno dodata vežba može da se zameni dok nema serija.
- **Podsetnik u Finish** za vežbe bez serija. Korisnik je izabrao da se trening završi bez dodatnih pitanja.
- **Izmena beleški iz istorije.** Beleške se pišu tokom treninga, u istoriji se samo čitaju.
- **Rad bez interneta.** Sve izmene traže vezu, kao i sada unos serija.
