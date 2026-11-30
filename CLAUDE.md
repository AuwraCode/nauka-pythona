# Nauka Pythona — instrukcje dla Claude Code

Lokalna aplikacja do nauki Pythona w stylu boot.dev: FastAPI + czysty HTML/JS + Monaco + SQLite.
Trzy rodzaje ćwiczeń na jednej stronie (`lesson.html`): lekcje kursu (`course/`), problemy algorytmiczne
z poziomami trudności (`problems/`) i zadania układane przez Claude z zaliczonych lekcji.
Publiczne repo (github.com/AuwraCode/nauka-pythona) — autor dodaje lekcje, znajomi pobierają je
przyciskiem „Aktualizacje” w Ustawieniach. Każdy uruchamia aplikację lokalnie, także na Windowsie.
Priorytet: prostota i szybkość. Nie dodawaj funkcji, o które nikt nie prosił — przydatne pomysły
wypisz na końcu jako propozycje.

**Nigdy nie commituj kluczy API.** Klucz z Ustawień leży w `data/anthropic_api_key`, a u autora także
w `.envrc` — oba są w `.gitignore`. Przed `git push` sprawdź, że nic takiego nie jest w indeksie.

## Polecenia

| Polecenie | Do czego |
|---|---|
| `make run` | serwer na http://127.0.0.1:8765 |
| `make test` | wszystkie testy: aplikacja + walidacja treści kursu |
| `make check` | tylko walidacja treści (lekcje i problemy) — po każdej zmianie w `course/` albo `problems/` |
| `make new-lesson MODULE=02 SLUG=listy TITLE="Listy"` | szkielet lekcji, który od razu przechodzi `make check` |
| `make vendor` | lokalna kopia Monaco (praca bez internetu) |

Ręczne sprawdzanie nigdy na prawdziwym postępie użytkownika (`data/progress.db`):
`LEARN_DB=<katalog tymczasowy>/test.db uv run main.py`.

## Mapa kodu

- `app/course.py` — skan `course/` i `problems/` przy każdym żądaniu; ID lekcji = slugi bez numerów
  (`podstawy/zmienne`). W bazie postępu problem ma klucz `problem:<slug>`, zadanie od AI `ai:<id>`.
  Ikona modułu (`course/NN-slug/icon.svg`) idzie przez `/api/modules/{slug}/icon.svg` do `<img>` — nigdy
  do `innerHTML` (to SVG, czyli potencjalnie skrypt).
- `app/runner.py` — pytest w subprocessie: katalog tymczasowy z `solution.py` (kod z edytora) i kopią
  `test_solution.py`, timeout 10 s, wyniki z JUnit XML. `marker="public"` uruchamia tylko testy jawne.
  Dokładany `conftest.py` zapisuje przy nieudanej asercji `==`/`is` wartości „oczekiwano / otrzymano”
  (tylko z głównego przebiegu). pytest startuje z `-p pytester`, bo sprawdzarki w module 05 uruchamiają
  przez niego testy napisane przez ucznia na poprawnej i zepsutych implementacjach.
- `app/explain.py` — „Wyjaśnij mój błąd”: Claude (domyślnie `claude-opus-5-5`, `LEARN_AI_MODEL`) dostaje
  lekcję, kod ucznia i wyniki testów — nigdy `solution.py`. Testy podstawiają `explainer` w `create_app`,
  a `tests/conftest.py` kieruje SDK na martwy adres, więc żaden test nie woła prawdziwego API.
- `app/generator.py` — „Zadania od AI”: Claude (structured outputs, ten sam model co wyjaśnienia) dostaje
  zaliczone lekcje z nagłówkami teorii, listę nieprzerobionych i tytuły poprzednich zadań. Zadanie trafia do
  bazy dopiero po kontroli jak w `make check` (wzorzec przechodzi, starter oblewa); przy błędach model dostaje
  raport i jedną szansę na poprawkę. Testy podstawiają `task_generator` w `create_app` albo `ask` w
  `generate_task` — nigdy nie wołają API.
- `app/content_rules.py` — zasady treści wspólne dla walidatora i zadań od AI (formy rodzajowe, pary ❌/✅,
  komunikaty asercji, linie kodu do 72 znaków).
- `app/settings.py` — klucz wklejony w Ustawieniach (plik w `data/`, prawa 600; zmienna środowiskowa ma
  pierwszeństwo). `app/updates.py` — `git fetch` / `git pull --ff-only` dla przycisku aktualizacji.
- Windows: runner ma osobną ścieżkę (grupa procesów przez `CREATE_NEW_PROCESS_GROUP`, zabijanie przez
  `taskkill /T`, `SYSTEMROOT` w środowisku). Na Windowsie nie ma `make` — w README są odpowiedniki `uv run`.
- `app/db.py` — SQLite: zaliczenia, podpowiedzi, wersje robocze kodu, dni aktywności z liczbą uruchomień
  testów (mapa w menu głównym), próby Livecodingu, zadania od AI. Nowa kolumna w starej bazie → `_migrate`
  (znajomi aktualizują aplikację, a ich `progress.db` zostaje).
- `app/server.py` — API. Lekcje, problemy i zadania od AI mają wspólne trasy (`exercise_routes`: treść,
  draft, podpowiedzi, rozwiązanie po zaliczeniu, run, explain) pod `/api/lessons/…`, `/api/problems/…`,
  `/api/ai/tasks/…`; `/api/dashboard` zasila menu główne. Serwer wykonuje kod z żądań, więc: nasłuch tylko
  na 127.0.0.1, `TrustedHostMiddleware` i wymagany nagłówek `X-Learn: 1` dla każdego żądania innego niż GET.
- `app/static/` — frontend bez frameworka: `index.html` (menu główne), `course.html`, `problems.html`, `ai.html`,
  `lesson.html` (ćwiczenie: `?id=`, `?problem=`, `?ai=`), `livecoding.html`, `settings.html`. `common.js` dokłada
  zakładki w górnym pasku i bierze źródło Monaco z `/api/config`.
- `tests/` — testy aplikacji; `tests/test_course_content.py` i `tests/test_problems_content.py` to walidator
  treści (`make check`).

## Generowanie lekcji (kolejne partie treści)

Kontrakt plików jest w README.md, sekcja „Kontrakt lekcji”. Przy generowaniu:

1. Zacznij od `make new-lesson` i podmień przykładową funkcję `double` na właściwe zadanie.
2. Tekst po polsku, nazwy w kodzie po angielsku. Polecenia w trybie rozkazującym („Napisz funkcję…”),
   bez form rodzajowych w zwrotach do ucznia („zrobiłeś/zrobiłaś”).
3. Trudność rośnie w obrębie modułu; zadanie na 15–40 minut, zwykle 2–4 funkcje.
4. Teoria z przykładami, które da się uruchomić — trudniejsze miejsca krok po kroku (wartości pośrednie,
   tabelka obrotów pętli). Nie zakładaj wiedzy z dalszych modułów (moduł 10 zakłada wszystkie).
   Plan tematów modułu jest w jego `README.md` — trzymaj się go i aktualizuj. Linie w blokach kodu
   (`lesson.md`, `hints.md`) mają najwyżej 72 znaki — dłuższy komentarz przenieś nad linię kodu.
5. Sekcja `## Typowe błędy` przed `## Zadanie`: 3–5 pomyłek z parą ❌ / ✅ i jednym zdaniem „dlaczego”,
   na przykładach analogicznych do zadania, ale nie jego rozwiązaniu. W module 10 jej nie ma (Livecoding).
6. Każde zachowanie sprawdzane w testach opisz w `## Zadanie` — zwłaszcza kiedy `TypeError`, a kiedy `ValueError`.
7. Testy: `parametrize`, asercja zawsze `assert result == expected, f"{wywołanie} powinno zwrócić {expected!r},
   a zwróciło {result!r}"` (wynik po lewej — z tego powstaje widok „Oczekiwano / Otrzymano”), przypadki
   brzegowe (pusty input, `None`, zły typ przez `pytest.raises`), floaty przez `pytest.approx`.
   Unikaj wartości na granicy zaokrąglenia (np. `round(2.675, 2)`), losowości i zależności od kolejności.
8. Wartości oczekiwane licz, nie zgaduj — sprawdź je, uruchamiając rozwiązanie wzorcowe. To samo dotyczy
   wyników podanych w przykładach teorii.
9. Starter: wszystkie funkcje zdefiniowane, `pass` w środku — testy mają oblewać na asercjach, a nie
   na błędzie importu. Starter nie może się zapętlić (timeout zabiera wszystkie wyniki).
10. Lekcje, w których uczeń pisze testy: w module 05 sprawdzarka z poprawną implementacją i jej zepsutymi
    kopiami (`mutant(stary, nowy)`) uruchamia testy ucznia przez `pytester` — format opisuje
    `course/05-testy-pytest/README.md`; zepsuta kopia musi oblać co najmniej jeden test ucznia.
    Lekcja 08-07 robi to prościej: woła funkcje testowe ucznia z fixture'em `client` na zepsutych wersjach API.
11. Moduł 10 (Livecoding): 2–4 przykłady z treści zadania jako testy `@pytest.mark.public` (jawne w trakcie
    próby), reszta testów zostaje ukryta do zatwierdzenia.
12. Zakończ `make check`. Gdy coś nie przechodzi, popraw treść lekcji, a nie walidator.
    Nowy moduł potrzebuje `README.md` i `icon.svg` w stylu istniejących ikon (24×24, linia 2 px,
    `#6aa8e0` + akcent `#ffd43b`) — obejrzyj ją wyrenderowaną, zanim uznasz za gotową.
13. Problemy (`problems/NN-slug/`): kontrakt w `problems/README.md` — `problem.md` z `## Przykłady`
    i `## Ograniczenia`, `meta.toml` (difficulty, 1–3 tagi z `PROBLEM_TAGS`, `requires` = moduł kursu).
    Dane wejściowe zawsze poprawne (bez testów `TypeError`); oryginalne treści, nie kopie z serwisów z zadaniami.
14. Publikacja (tylko na prośbę autora): `git add course problems` → commit → `git push`. Znajomi pobiorą lekcje
    przyciskiem w Ustawieniach; zmiany w `app/*.py`, `main.py` albo zależnościach wymagają u nich restartu.

## Konwencje

- Zależności przez `uv add` (Python 3.14); żadnego pip ani npm.
- Moduł 07 (async): testy wywołują kod przez `asyncio.run()` — bez pytest-asyncio.
- Moduł 08 (FastAPI): testy przez `fastapi.testclient.TestClient` (zależność `httpx2` już jest).
- Nazwy folderów: `NN-slug`, tylko ASCII (`petle`, nie `pętle`). Zmiana sluga gubi postęp lekcji.
