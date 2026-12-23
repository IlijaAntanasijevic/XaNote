# Vodič za implementaciju: beleške, brže učitavanje i izmena vežbi

Ovaj fajl vodi agenta kroz ceo posao, celinu po celinu. Kaže **šta** se radi, zašto i kada je gotovo. **Kako** se radi, agent odlučuje kad pročita kod.

Pozadina i tehnički predlozi su u `PLAN_PROSIRENJA_TRENINGA.md`. Ako se plan i ovaj vodič razlikuju, važi vodič. Ako se vodič i kod razlikuju, agent pita.

Koraci za korisnika (baza, merge, deploy) su na kraju, u delu „Šta radi korisnik i kada".

## Stanje

Agent menja status u istom commitu u kom završava celinu.

| Celina | Šta donosi | Branch | Kreće od | Spaja se u | Faza u planu | Status |
|---|---|---|---|---|---|---|
| 0 | Dokumenti u repou | `v3` | `v1` | | 0 | završeno |
| 1 | Brže učitavanje i „Last" iz bilo kog treninga | `fix/workout-loading` | već napravljena | **`v1`** | 2 | u produkciji |
| 2 | Beleške za trening i vežbu | `feature/workout-notes` | `v3` | `v3` | 1 | u produkciji |
| 3 | Dodavanje i zamena vežbe tokom treninga | `feature/change-exercises` | `v3` | `v3` | 3 | u produkciji |
| 3b | Preskakanje vežbe za taj dan | `feature/skip-exercise` | `v3` | `v3` | 3b | u produkciji |
| 4 | Čuvanje template-a u Finish | `feature/finish-template` | `v3` | `v3` | 4 | u produkciji |
| 5 | Vreme od poslednje serije | `feature/rest-time` | `v3` | `v3` | 5 | u produkciji |
| Puštanje | Celine 2 do 5 zajedno | `v3` | | **`v1`** | | završeno |
| 7 | Dorade posle puštanja: prošle beleške, prekidač za pauzu, stanje servera | `feature/workout-improvements` | `v1` | **`v1`** | | čeka merge |
| 6 | Uklanjanje starog endpointa | `fix/remove-last-workout-endpoint` | `v1` | **`v1`** | 2, „Naknadno" | nije početo |

Statusi: `nije početo`, `u toku`, `čeka merge`, `u v3`, `u produkciji`, `završeno`, `blokirano: <razlog>`.

Celine idu redom, jedna po jedna. Skoro sve menjaju `SessionActive.jsx`, pa bi paralelan rad pravio konflikte.

## Grane

```
v1  ──●── celina 1 ──●─────────────────────────●── puštanje v3 ──●── celina 6
      │              │ v1 se prenosi u v3      │
v3    └──────────────●── 2 ─ 3 ─ 3b ─ 4 ─ 5 ───┘
```

- **`v1` je produkcija.** Svaki merge u nju odmah pušta frontend na Vercel.
- **`v3` je zajednička grana** za celine 2 do 5. Merge u nju ne pušta ništa u produkciju.
- **Celina 1 ide pravo u `v1`**, jer rešava problem koji korisnik ima sada i ne traži izmenu baze.
- **Posle svakog merge-a u `v1`**, i kad je to hitna ispravka, `v1` se prenosi u `v3` pre nastavka rada. Obavezno posle celine 1, jer celine 2 do 5 grade na njoj.
- PR celina 2 do 5 mora imati **`v3` kao base**. GitHub sam ponudi `v1`, pa to treba promeniti.
- PR iz `v3` u `v1` se spaja kao merge commit, ne squash, da svaka celina zadrži svoj commit.
- Stara grana `v2` je iz decembra 2025. i cela je već u `v1`. Ne koristi se.

---

## Pravila za agenta

### Agent ne donosi odluke umesto korisnika

Kad postoji izbor ili nejasnoća, agent staje i pita korisnika preko **AskUserQuestion**. Ne bira sam pa javlja naknadno.

**Obavezno pita kada:**

- nešto u vodiču, planu ili kodu nije jasno, ili se ne slaže;
- postoji više načina, a korisnik bi razliku video na ekranu, u podacima ili u ponašanju aplikacije;
- treba tekst, raspored ili izgled koji ovde nije naveden;
- posao traži nešto van opisa celine: novu biblioteku, dodatnu funkciju, prepravku drugog koda, izmenu baze ili pravila pristupa;
- nešto ne može da se uradi kako piše, ili test pada iz razloga koji nema veze sa celinom;
- naiđe na bag van celine. Prijavi ga i pita, ne popravlja ga usput.

**Ne pita** za čisto tehničke stvari koje korisnik ne vidi: imena funkcija, raspored koda po fajlovima, oblik upita, način pisanja testova. To određuje prema postojećem kodu.

Ako nije siguran u koju grupu nešto spada, pita.

**Kako pita:** pitanje mora da se razume samo za sebe, jer korisnik možda vidi samo njega. Jednostavnim jezikom, 2 do 4 opcije, preporučena prva, uz posledicu svake. Povezana pitanja idu zajedno, najbolje pre početka celine. Odgovor upisuje u „Dnevnik odluka", da sledeći agent ne pita isto.

Svaka celina ima spisak **„Pitaj pre početka"**. To su predlozi iz plana koje korisnik još nije izričito potvrdio.

### Tok rada za svaku celinu

1. Pročitati ovaj vodič, odgovarajuću fazu plana i kod koji se menja.
2. Proveriti da su prethodne celine spojene, a za celine 2 do 5 i da `v3` sadrži sve iz `v1`. Ako ne, stati i reći korisniku.
3. Postaviti pitanja iz „Pitaj pre početka".
4. Napraviti granu od svežeg stanja grane iz kolone „Kreće od". Grana za celinu 1 već postoji.
5. Implementirati, sa testovima za novu logiku.
6. Pokrenuti BE i FE testove, lint i build. Uporediti sa tabelom „Početno stanje testova".
7. Proveriti u aplikaciji sve stavke iz „Gotovo je kad".
8. Komitovati na granu te celine, uz izmenjen status.
9. **Pitati** korisnika pre push-a i otvaranja PR-a. PR ide u granu iz kolone „Spaja se u".
10. Na kraju reći: šta je urađeno, šta nije provereno i šta korisnik treba da uradi, sa vezom na deo na kraju fajla.

### Šta agent nikad ne radi

- Ne spaja u `v1` i ne pokreće deploy. Merge u `v1` odmah pušta aplikaciju u produkciju.
- Ne spaja PR u `v3` dok korisnik to ne kaže za taj PR.
- Ne menja pravu bazu bez izričite potvrde za tačan SQL koji je pokazao.
- Ne briše i ne menja postojeće treninge, serije, vežbe i template-e korisnika.
- Ne traži i ne ispisuje lozinke i ključeve.

### Testiranje: lokalni backend koristi pravu bazu

`backend/.env` pokazuje na pravi Supabase projekat. Trening otvoren lokalno je pravi trening i ulazi u istoriju i grafikone.

- Automatski testovi moraju koristiti lažne podatke i ne smeju da zovu bazu.
- Vercel preview za `v3` nije dovoljan za proveru. Backend na Renderu odbija zahteve sa preview adresa i nema novi kod. Provera se radi lokalno.
- Pre ručne provere koja nešto upisuje, agent pita koji nalog da koristi. Prijavu obavlja korisnik.
- Agent na kraju navede šta je upisao tokom provere i pita da li to da se obriše.
- Korisnikov server možda radi na portu 8000. Agent ga ne gasi, nego koristi drugi port.

### Commit

Jedna celina, jedna grana, jedan commit. Commit može da sadrži više stvari ako pripadaju istoj celini (BE, FE, testovi, migracija). Ako agent smatra da celinu treba podeliti, pita. Poruka je na engleskom, kao dosadašnje u repou: šta se menja u prvom redu, zašto ispod.

---

## Odluke koje je korisnik već doneo

Ne pitati ponovo.

- Beleška na vežbi važi samo za taj trening. Vidi se i u istoriji, a u sledećem treningu istog template-a stoji kao prošla (celina 7).
- Beleške se otvaraju preko ikonice.
- Čuvanje template-a se nudi na kraju, u Finish: novi sa nazivom, ažuriranje postojećeg ili preskakanje.
- Vežba koja već ima serije ne može da se zameni.
- „Last" se traži po vežbi, iz bilo kog treninga.
- Nova vežba može da se napravi bez izlaska iz treninga.
- Vreme od poslednje serije se prikazuje bez zvuka i obaveštenja. Prekidačem se bira da li se ekran sam otvara (celina 7).
- Vežba bez ijedne serije u završenom treningu je preskočena. Tokom treninga nema oznake, `Skip` samo otvara sledeću vežbu.
- Finish ne pita za vežbe bez serija. Ako u celom treningu nema nijedne serije, nudi samo `Discard workout`.
- „Skipped" piše samo u novim treninzima, stari zadržavaju „No sets".
- Preskočena vežba uvek ostaje u template-u, i pri ažuriranju i u novom.
- Arhiviranje vežbi nije deo ovog posla.

**Najvažnije pravilo celog posla: unete serije se nikad ne smeju izgubiti.**

---

## Celina 0: dokumenti u repou

- **Branch:** `v3`
- **Commit:** `Add training plan and implementation guide`

**Završeno.** Plan i ovaj vodič su prvi commit na `v3`. Od istog commita je napravljena i `fix/workout-loading`, pa dokumenti u `v1` stižu zajedno sa celinom 1.

---

## Celina 1: brže učitavanje treninga

- **Branch:** `fix/workout-loading`
- **Commit:** `Load the active workout and last sets in one request`

**Problem.** Pri otvaranju aktivnog treninga forma se prikaže nepopunjena, pa se predložena težina, ponavljanja i red „Last" pojave tek posle 2 do 3 s. FE šalje tri zahteva jedan za drugim, što je 8 uzastopnih poziva ka bazi. Brojevi mogu da se promene baš kad korisnik krene da pritisne `Log set`. Uz to, „Last" gleda samo poslednji trening istog template-a, pa dodata vežba ne bi imala predlog.

**Prvo, pre bilo koje izmene koda:** pokrenuti sve postojeće testove, lint i build i upisati rezultat u „Početno stanje testova". Bez toga se kasnije ne zna šta je pokvarila nova izmena. `pytest` nije u `requirements.txt` ni u okruženju `backend/venv`, pa ga treba instalirati.

**Šta se radi**

- Aktivan trening, današnje serije i prošle serije stižu u jednom zahtevu.
- Prošle serije se traže po vežbi, u poslednjem završenom treningu u kom ona ima serije, bez obzira na template.
- Isto važi i kad se pokrene nov trening.
- Uklanja se FE kod za stari način i nekorišćena metoda `get_previous_session_data`. Stari endpoint **ostaje** do celine 6.

**Mora da važi**

- Forma se ne prikazuje dok predlozi nisu stigli, i brojevi se posle toga ne menjaju sami.
- Ako prošle serije ne mogu da se učitaju, trening se ipak otvara.
- Prekid veze se ne sme prikazati kao „nema aktivnog treninga". Tada ostaje poruka o grešci sa `Try again`.
- Otkazani treninzi se ne računaju kao „Last".

**Pitaj pre početka**

- Da li `pytest` dodati u repo (npr. poseban fajl za razvojne pakete) ili ga samo instalirati lokalno?
- Ako neki testovi već padaju: popraviti ih zasebno ili samo zabeležiti?
- Šta da piše u redu „Last" kad prošle serije nisu mogle da se učitaju: ništa, ili kratka poruka?

**Gotovo je kad**

- Otvaranje aktivnog i pokretanje novog treninga prikažu popunjenu formu iz prve.
- Vežba rađena u jednom template-u pokazuje „Last" i u drugom.
- Izmereno je trajanje pre i posle i javljeno korisniku. Pre izmene je oko 3 s, a oko 1 s je procena, ne obećanje.
- Testovi pokrivaju: nema aktivnog treninga, greška baze, izbor najnovijeg završenog treninga, greška samo u prošlim serijama.

Ako je i dalje sporo, agent **pita** pre bilo kakve izmene provere tokena, jer je to bezbednosni kod.

---

## Celina 2: beleške

- **Branch:** `feature/workout-notes`
- **Commit:** `Add notes to workouts and exercises`

**Problem.** Tokom treninga nema gde da se zapiše nešto o celom treningu ili o jednoj vežbi (podešavanje sprave, bol, utisak).

**Šta se radi**

- Kolona `notes` u `workout_sessions` i `session_exercises`, kao nova migracija u repou. U oba foldera sa migracijama, kao i prethodna.
- Čuvanje i brisanje beleške za trening i za vežbu u treningu.
- Jedna ikonica za trening i jedna za trenutnu vežbu. Ikonica pokazuje da li beleška postoji.
- Obe beleške se vide u detaljima završenog treninga.

**Mora da važi**

- Tekst koji korisnik kuca ne sme da nestane ako čuvanje ne uspe ili ako slučajno dodirne ekran pored prozora.
- Beleška ne utiče na serije i ne prekida unos.
- `Log set` ostaje vidljiv bez skrolovanja na telefonu.
- Korisnik može da menja samo svoje beleške.
- Ikonice imaju naziv za čitač ekrana i dovoljno veliku površinu za dodir.

**Pitaj pre početka**

- Izgled i mesto ikonica. Pokazati predlog, najbolje sliku.
- Da li je granica od 1000 znakova u redu?
- Da li korisnik sam pokreće SQL nad pravom bazom ili to radi agent posle potvrde? Lokalni backend koristi pravu bazu, pa kolone moraju postojati već za probu ove celine, a ne tek na kraju.

**Gotovo je kad** obe beleške prežive osvežavanje strane i završetak treninga, vide se u istoriji, a brisanje teksta briše belešku.

---

## Celina 3: dodavanje i zamena vežbe tokom treninga

- **Branch:** `feature/change-exercises`
- **Commit:** `Add and replace exercises during a workout`

**Problem.** Trening pokrenut iz template-a ima zaključan spisak vežbi. Ako korisnik hoće da doda ili promeni vežbu, mora da prekine trening.

Trening već ima svoju kopiju spiska, pa novi template za ovo nije potreban. Serije su vezane za tu kopiju i zato mogu da ostanu.

**Šta se radi**

- Dodavanje postojeće vežbe u aktivan trening, preko pretrage.
- Zamena vežbe koja još nema serije.
- Pravljenje nove vežbe iz iste pretrage, kad tražena ne postoji.
- Dodata i zamenjena vežba odmah imaju „Last".

**Mora da važi**

- Nijedna serija ne nestaje, ni na ekranu ni u bazi. Ništa u ovoj celini ne briše vežbe iz treninga, jer baza sa njima briše i serije.
- Server sam odbija zamenu vežbe sa serijama. Sakriveno dugme nije dovoljno.
- Server proverava da vežba pripada korisniku. Pravila u bazi to ne proveravaju.
- Ista vežba ne može dvaput u isti trening. Ponovljen zahtev posle prekida veze ne pravi duplikat.
- Izmene su moguće samo u aktivnom treningu.
- Template se u ovoj celini ne menja.

**Pitaj pre početka**

- Da li nova vežba ide na kraj spiska (predlog iz plana) ili odmah iza trenutne?
- Da li se posle dodavanja odmah otvara nova vežba (predlog iz plana) ili se ostaje na trenutnoj?
- Kad se zameni vežba koja već ima belešku: beleška ostaje (predlog iz plana) ili se briše?

**Gotovo je kad** prođe glavni scenario: uneti 3 serije, dodati vežbu i uneti joj seriju, zameniti neku praznu vežbu, osvežiti stranu. Sve 4 serije su tu, na ekranu i u istoriji posle završetka. Radi i u treningu bez ijedne vežbe.

---

## Celina 3b: preskakanje vežbe

- **Branch:** `feature/skip-exercise`
- **Commit:** `Skip an exercise and show it as skipped in history`

**Problem.** Vežba je u template-u, ali je korisnik tog dana ne radi. Nema način da je preskoči: 0 ponavljanja ne može da se upiše, dugme za sledeću vežbu se pojavi tek posle svih serija, a vežbu ne želi da obriše iz template-a.

**Šta se radi**

- `Skip` kod vežbe koja nema serije otvara sledeću vežbu.
- U istoriji takva vežba piše „Skipped". Stari treninzi zadržavaju „No sets".

Samo FE. Baza i server se ne menjaju. Tabela posledica je u planu, faza 3b, i ona je spisak za proveru.

**Mora da važi**

- `Skip` ne upisuje i ne briše ništa. Template ostaje isti.
- Ne upisuje se serija sa 0 ponavljanja, jer bi pokvarila „Last" i grafikon.
- Vežba sa bar jednom serijom nije preskočena i nema `Skip`.
- Korisnik može da se vrati na preskočenu vežbu i unese seriju.
- `Log set` ostaje glavno dugme i vidljiv je bez skrolovanja na telefonu.

**Pitaj pre početka**

- Gde stoji `Skip`, kad je na istom mestu već `Replace exercise` iz celine 3? Pokazati predlog, najbolje sliku.
- Šta kad u celom treningu nema nijedne serije: Finish ga sačuva kao trening sa svim preskočenim vežbama (kao sada), ili ponudi samo `Discard workout`?

**Gotovo je kad** korisnik preskoči vežbu, završi trening i u istoriji vidi „Skipped", a sledeći trening iz istog template-a ima tu vežbu i „Last" sa poslednjim stvarnim serijama.

---

## Celina 4: čuvanje template-a u Finish

- **Branch:** `feature/finish-template`
- **Commit:** `Offer to save changed exercises as a template when finishing`

**Problem.** Kad se spisak vežbi promeni tokom treninga, izmena važi samo za taj dan. Korisnik bi morao ručno da napravi isti template.

**Šta se radi**

- Ako se vežbe razlikuju od template-a, Finish nudi: ažuriranje postojećeg, novi template sa nazivom, ili ništa.
- Ako nema razlike, Finish izgleda kao sada.

**Mora da važi**

- Završetak treninga ne zavisi od template-a. Ako čuvanje template-a ne uspe, trening i dalje može da se završi.
- Ponovljen klik ne pravi dva ista template-a.
- Postojeći template se menja samo kad korisnik to izričito izabere.
- Ažuriranje sada prvo briše stari spisak pa upisuje novi. Ako upis pukne, template ostaje prazan, pa korisnik mora moći odmah da pokuša ponovo.

**Pitaj pre početka**

- Da li završen trening u istoriji zadržava naziv starog template-a (predlog iz plana: da) ili dobija naziv novog?
- Da li rizik od praznog template-a rešiti sada na serveru ili ostaviti kako jeste?

**Gotovo je kad** sva tri izbora rade i strana Templates pokazuje tačan spisak i redosled. Poređenje spiskova ima test.

---

## Celina 5: vreme od poslednje serije

- **Branch:** `feature/rest-time`
- **Commit:** `Show a rest screen after each set`

**Problem.** Korisnik ne vidi koliko dugo odmara između serija.

**Šta se radi**

- Posle svakog `Log set` otvara se pauza preko celog ekrana: vreme od poslednje unete serije u celom treningu i sledeća vežba, serija, kilaža i ponavljanja.
- `Start set N` završava pauzu i vraća formu. `Hide` samo sklanja ekran, a dodir na `Rest 1:32` pored broja serije ga vraća.

**Mora da važi**

- Pre prve serije se ne prikazuje.
- Osvežavanje strane ne vraća vreme na nulu, kao ni ispravka postojeće serije.
- Otkucavanje ne remeti polja za unos.

**Pitaj pre početka**

- Tekst i mesto. Predlog iz plana je bio „rest 1:32" pored trajanja, korisnik je izabrao ceo ekran.
- Šta posle duge pauze: broji dalje ili se sakrije posle nekog vremena?

**Gotovo je kad** vreme krene posle serije, nastavi posle osvežavanja i ne menja se kad se serija ispravi.

---

## Puštanje: `v3` u `v1`

- **PR:** iz `v3` u `v1`, naslov `Add workout notes, exercise changes and rest time`

**Šta se radi**

- `v1` se prenese u `v3`, pa se ponovo pokrenu svi testovi, lint i build.
- Prođe se ceo trening od početka do kraja, sa svim novim stvarima zajedno: beleške, dodata i zamenjena vežba, vreme odmora, nov template, istorija.
- Agent potvrdi da kolone `notes` postoje u pravoj bazi. Samo čita, ne menja.
- Otvori se PR, uz pitanje korisniku. U opisu PR-a stoji spisak celina i koraci iz dela „Puštanje `v3`".

**Gotovo je kad** ceo scenario prođe lokalno i nijedna unesena serija ne nedostaje. Merge radi korisnik.

---

## Celina 6: uklanjanje starog endpointa

- **Branch:** `fix/remove-last-workout-endpoint`
- **Commit:** `Remove the unused last-workout endpoint`

**Problem.** Posle celine 1 `GET /api/progress/template/{id}/last-workout` više nikom ne treba. Ne sme da se obriše ranije, jer ga još pozivaju stare verzije aplikacije koje su ostale otvorene u browseru.

**Šta se radi:** brišu se ruta, servisna metoda i testovi, ako postoje.

**Pitaj pre početka**

- Da li je celina 1 u produkciji i koliko dugo? Predlog je da prođe bar 7 dana.

**Gotovo je kad** u repou nema nijednog poziva tog endpointa i svi testovi prolaze.

---

## Šta radi korisnik i kada

Agent ovo ne radi umesto tebe. Baza je izuzetak, ako mu potvrdiš tačan SQL.

### Kako se aplikacija pušta

- **Frontend:** Vercel, `xa-note.vercel.app`. Svaki merge u `v1` ide odmah u produkciju.
- **Backend:** Render, `xanote.onrender.com`. README kaže da se i on pušta automatski, ali to nije provereno.
- **Baza:** Supabase, projekat `GymNotesKiro`. Izmene se nikad ne puštaju same.

### Jednom, pre merge-a celine 1

- [ ] U Renderu proveri da je `Auto-Deploy` uključen i da prati granu `v1`. Ako nije, posle svakog merge-a u `v1` klikni `Manual Deploy`.

### Kad se šta radi

| Kada | Šta radiš | Ide u produkciju? |
|---|---|---|
| Celina 1 je gotova | Spoji PR u `v1`, po koracima ispod | **Da** |
| Pre probe celine 2 | **Dodaj kolone u bazu** (SQL ispod) | Baza da, aplikacija ne |
| Celine 2, 3, 3b, 4 i 5 | Pogledaj i spoji svaki PR u `v3` | Ne |
| Sve su u `v3` | Spoji PR `v3` u `v1`, po koracima ispod | **Da** |
| Bar 7 dana posle celine 1 u produkciji | Spoji celinu 6 u `v1` | **Da** |

### Svaki merge u `v1`

- [ ] **Radi to kad nemaš aktivan trening.** Frontend i backend se ne puštaju istog trenutka, pa nove funkcije nekoliko minuta mogu da vraćaju grešku.
- [ ] Na GitHub-u izaberi `Create a merge commit`.
- [ ] Sačekaj da i Vercel i Render završe, pa osveži aplikaciju na telefonu.
- [ ] Uradi proveru ispod i reci agentu da je u produkciji.

### Šta proveriti u produkciji

**Posle celine 1:** pokreni trening. Forma se pojavi odmah popunjena.

**Puštanje `v3`,** jedan trening, ovim redom:

- [ ] Pre merge-a: kolone `notes` postoje u bazi.
- [ ] Unesi seriju. Otvori se ekran za pauzu i vreme krene. Probaj `Hide` i `Start set`.
- [ ] Upiši belešku za trening i za vežbu.
- [ ] Dodaj vežbu i unesi joj seriju. Zameni neku praznu vežbu.
- [ ] Jednu vežbu preskoči sa `Skip`.
- [ ] Osveži stranu. Obe serije i obe beleške su i dalje tu.
- [ ] U Finish sačuvaj nov template i završi trening.
- [ ] U istoriji su sve serije i beleške, a preskočena vežba piše „Skipped".
- [ ] Na strani Templates je nov template, i u njemu je i preskočena vežba.

**Posle celine 6:** pokreni trening. „Last" i dalje radi.

### SQL za celinu 2

Supabase Dashboard, SQL Editor. Može odmah, jer sadašnjoj aplikaciji ne smeta i ne menja postojeće podatke. Najkasnije pre probe celine 2.

```sql
ALTER TABLE workout_sessions ADD COLUMN IF NOT EXISTS notes TEXT;
ALTER TABLE session_exercises ADD COLUMN IF NOT EXISTS notes TEXT;
```

### Ako nešto krene loše posle deploya

1. U Vercelu vrati prethodni deploy (`Rollback`), i isto u Renderu ako je problem na serveru.
2. Vraćanje posle puštanja `v3` vraća celine 2 do 5 zajedno. Celina 1 ostaje.
3. Kolone u bazi ne diraj. Stara verzija radi i sa njima, a brisanjem bi izgubio beleške.
4. Javi agentu šta si video i u koje vreme.

---

## Početno stanje testova

Popunjava agent na početku celine 1, pre izmena koda.

| Provera | Rezultat | Datum |
|---|---|---|
| BE testovi | 382 prolaze, 2 padaju: `test_health_check_with_unhealthy_services` i `test_complete_session` | 23.12.2026. |
| FE testovi | 5 prolazi | 23.12.2026. |
| Lint | 9 grešaka i 4 upozorenja | 23.12.2026. |
| Build | prolazi | 23.12.2026. |

BE testovi se pokreću iz `backend/`, posle `pip install -r requirements-dev.txt`, komandom `python -m pytest`.

## Dnevnik odluka

Agent upisuje svaki odgovor korisnika.

| Datum | Celina | Pitanje | Odluka |
|---|---|---|---|
| 22.12.2026. | sve | Početne odluke | Vidi „Odluke koje je korisnik već doneo" |
| 22.12.2026. | sve | Kako se pušta u produkciju? | Celina 1 odmah u `v1`, celine 2 do 5 zajedno preko `v3` |
| 23.12.2026. | 1 | Da li `pytest` ide u repo? | Da, u poseban fajl `backend/requirements-dev.txt` |
| 23.12.2026. | 1 | Šta sa testovima i lint greškama koji su padali i ranije? | Popraviti zasebno, na posebnoj grani, ne u celini 1 |
| 23.12.2026. | 1 | Šta piše u redu „Last" kad prošle serije ne mogu da se učitaju? | Kratka poruka: „Couldn't load last sets" |
| 23.12.2026. | 1 | Na čemu se radi ručna provera? | Na korisnikovom nalogu u pravoj bazi, sa probnim podacima čiji naziv počinje sa „TEST". Google prijava lokalno radi samo na `http://localhost:5174/` |
| 23.12.2026. | 1 | Kada je celina 1 puštena u produkciju? | 23.12.2026, zajedno sa popravkom starih testova i lint grešaka |
| 23.12.2026. | 2 | Gde stoje ikonice za beleške? | Za trening pored `Finish`, za vežbu desno od njenog naziva. Prazna je siva i iscrtana, popunjena bela kad beleška postoji |
| 23.12.2026. | 2 | Koliko je dugačka beleška? | Najviše 1000 znakova |
| 23.12.2026. | 2 | Ko dodaje kolone `notes` u bazu? | Agent, posle potvrde. Dodate su 23.12.2026. |
| 23.12.2026. | 2 | Kako se u listi označava otvorena vežba? | Beli okvir, bez teksta. Zaseban commit na grani celine 2 |
| 23.12.2026. | 2 do 5 | Na čemu se radi ručna provera od celine 2? | Na probnoj bazi u Dockeru, napravljenoj iz `supabase/migrations`, sa izmišljenim podacima. Prijava i prava baza nisu potrebne |
| 23.12.2026. | 3 | Gde ide vežba dodata tokom treninga? | Korisnik bira posle koje vežbe, u polju `Add after` u prozoru za dodavanje. Unapred je izabrana trenutna vežba |
| 23.12.2026. | 3 | Šta se otvara posle dodavanja? | Ostaje trenutna vežba |
| 23.12.2026. | 3 | Šta biva sa beleškom kad se vežba zameni? | Briše se |
| 23.12.2026. | 3 | Gde stoji dugme za zamenu? | Tekst `Replace exercise` ispod `Log set`, samo dok vežba nema serije |
| 23.12.2026. | 3b | Kako se beleži da vežba danas nije rađena? | Bez oznake u treningu: `Skip` samo otvara sledeću vežbu, a vežba bez serija je preskočena kad se trening završi |
| 23.12.2026. | 3b | Šta kad se pritisne Finish, a neka vežba nema serija? | Sama postaje preskočena, bez pitanja i podsetnika |
| 23.12.2026. | 3b | Kako se vidi u istoriji? | „Skipped" samo u novim treninzima, stari zadržavaju „No sets" |
| 23.12.2026. | 3b | Gde stoji `Skip`? | Ispod naziva vežbe, odmah desno od `Set 1`, dalje od ikonice za belešku. Samo dok vežba nema serije |
| 23.12.2026. | 3b | Šta kad u celom treningu nema nijedne serije? | Finish nudi samo `Discard workout` ili nastavak treninga |
| 23.12.2026. | 4 | Da li preskočene vežbe ulaze u template? | Da, uvek, i u postojeći i u nov |
| 23.12.2026. | 4 | Koji naziv trening nosi u istoriji kad se sačuva kao nov template? | Naziv novog. Trening se posle čuvanja prevezuje na nov template (plan je predlagao stari) |
| 23.12.2026. | 4 | Da li rizik od praznog template-a rešiti sada? | Da, na serveru. Nov spisak se upisuje preko starog, pa se tek onda uklanja višak |
| 23.12.2026. | 4 | Kako izgleda Finish kad se vežbe razlikuju? | Jedno dugme `Save to a template`, koje otvara izbor između postojećeg i novog |
| 23.12.2026. | 5 | Kako se prikazuje vreme od poslednje serije? | Preko celog ekrana posle svakog `Log set`, istim fontom kao u formi, uz sledeću vežbu, seriju, kilažu i ponavljanja |
| 23.12.2026. | 5 | Kako se izlazi iz pauze? | `Start set N` je završava. `Hide` je samo sklanja, a vraća se dodirom na `Rest 1:32` pored broja serije |
| 23.12.2026. | 5 | Šta posle duge pauze? | Broji dalje |
| 23.12.2026. | 5 | Šta pauza nudi kad je urađeno serija koliko i prošli put? | Sledeću vežbu, `Start Squat`. Još jedna serija iste vežbe ide preko `Hide` |
| 23.12.2026. | 5 | Šta kad se strana osveži usred pauze? | Ponovo se otvori sa tačnim vremenom. Sakrivena ili završena pauza ostaje takva |
| 23.12.2026. | Puštanje | Kada su celine 2 do 5 puštene u produkciju? | 23.12.2026. |
| 23.12.2026. | 7 | Kako se prenosi beleška na sledeći trening? | Trening istog template-a je prikazuje kao „Last time" iznad praznog polja, i za trening i za vežbu. Važi samo za taj jedan trening |
| 23.12.2026. | 7 | Iz kog treninga je prošla beleška? | Iz poslednjeg završenog treninga tog template-a, odbačeni se preskaču |
| 23.12.2026. | 7 | Kako se označava? | Tačka na ikonici beleške, stoji ceo trening |
| 23.12.2026. | 7 | Gde je prekidač za ekran pauze? | Na samom ekranu pauze. Kad je isključen, ostaje `Rest 1:32` pored broja serije |
| 23.12.2026. | 7 | Gde se to podešavanje čuva? | Uz nalog u Supabase-u (`user_metadata`), pa važi svuda i ne traži SQL |
| 23.12.2026. | 7 | Da li se posle istog broja serija kao prošli put nudi sledeća vežba? | Ne, ni u formi ni u pauzi. Menja odluku iz celine 5 |
| 23.12.2026. | 7 | Kako se vidi da server spava? | Tačka na vrhu: zelena kad radi, žuta dok se budi, crvena bez veze. Dok je aplikacija na ekranu proverava ga svakog minuta, pa ne može da zaspi |
