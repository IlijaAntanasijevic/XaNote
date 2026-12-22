# Predlog: brisanje vežbe i njena istorija

**Status: TBD.** Ništa od ovoga nije urađeno.

## Problem

- Brisanje vežbe briše i sve njene serije iz starih treninga. Prozor za potvrdu tvrdi suprotno: „historical workout data will be preserved" (`frontend/src/components/exercises/DeleteConfirmation.jsx`).
- Uzrok je u šemi: `session_exercises.exercise_id` ima `ON DELETE CASCADE`, a `exercise_sets` se brišu za njim (`backend/migrations/001_initial_schema.sql`). Vežba nestaje i iz šablona.
- Prava baza nije proverena. Pre bilo kakve izmene treba potvrditi da je ista kao šema u projektu.

## Zašto se ne radi odmah

Vežbe nisu ničim povezane osim svojim ID-jem. Kad korisnik obriše vežbu i kasnije napravi istu, dobija novu vežbu sa novim ID-jem i ne može da je poveže sa stanjem pre brisanja. Zato ni samo čuvanje istorije ne bi rešilo problem: stari podaci bi ostali, ali odvojeni od nove vežbe.

## Predlog

Arhiviranje umesto brisanja:

1. Baza: kolona `archived_at` u tabeli `exercises`.
2. BE: „Delete" upisuje `archived_at`, a spisak i pretraga vraćaju samo nearhivirane vežbe.
3. FE: spisak arhiviranih vežbi sa dugmetom za vraćanje. Vraćena vežba zadržava isti ID, pa i celu istoriju.

Traži izmenu baze, BE i FE, dakle i deploy servera. Vežbe koje su već obrisane ovim se ne vraćaju.

## Otvorena pitanja

- Da li pri pravljenju vežbe sa istim imenom ponuditi vraćanje arhivirane?
- Šta se dešava sa šablonima koji sadrže arhiviranu vežbu?
- Da li je potrebno i trajno brisanje?

Do tada: ne brisati vežbe čija je istorija važna.
