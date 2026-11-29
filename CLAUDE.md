# Nauka Pythona — instrukcje dla Claude Code

Lokalna aplikacja do nauki Pythona w stylu boot.dev: FastAPI + czysty HTML/JS + Monaco + SQLite.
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
| `make check` | tylko walidacja treści — uruchamiaj po każdej zmianie w `course/` |
| `make new-lesson MODULE=02 SLUG=listy TITLE="Listy"` | szkielet lekcji, który od razu przechodzi `make check` |
| `make vendor` | lokalna kopia Monaco (praca bez internetu) |

Ręczne sprawdzanie nigdy na prawdziwym postępie użytkownika (`data/progress.db`):
`LEARN_DB=<katalog tymczasowy>/test.db uv run main.py`.

## Mapa kodu

- `app/course.py` — skan `course/` przy każdym żądaniu; ID lekcji = slugi bez numerów (`podstawy/zmienne`).
- `app/runner.py` — pytest w subprocessie: katalog tymczasowy z `solution.py` (kod z edytora) i kopią
  `test_solution.py`, timeout 10 s, wyniki z JUnit XML. `marker="public"` uruchamia tylko testy jawne.
  Dokładany `conftest.py` zapisuje przy nieudanej asercji `==`/`is` wartości „oczekiwano / otrzymano”.
- `app/explain.py` — „Wyjaśnij mój błąd”: Claude (domyślnie `claude-opus-5-5`, `LEARN_AI_MODEL`) dostaje
  lekcję, kod ucznia i wyniki testów — nigdy `solution.py`. Testy podstawiają `explainer` w `create_app`,
  a `tests/conftest.py` kieruje SDK na martwy adres, więc żaden test nie woła prawdziwego API.
- `app/settings.py` — klucz wklejony w Ustawieniach (plik w `data/`, prawa 600; zmienna środowiskowa ma
  pierwszeństwo). `app/updates.py` — `git fetch` / `git pull --ff-only` dla przycisku aktualizacji.
- Windows: runner ma osobną ścieżkę (grupa procesów przez `CREATE_NEW_PROCESS_GROUP`, zabijanie przez
  `taskkill /T`, `SYSTEMROOT` w środowisku). Na Windowsie nie ma `make` — w README są odpowiedniki `uv run`.
- `app/db.py` — SQLite: zaliczenia, podpowiedzi, wersje robocze kodu, dni aktywności, próby Livecodingu.
- `app/server.py` — API. Serwer wykonuje kod z żądań, więc: nasłuch tylko na 127.0.0.1,
  `TrustedHostMiddleware` i wymagany nagłówek `X-Learn: 1` dla każdego żądania innego niż GET.
- `app/static/` — frontend bez frameworka; `common.js` bierze źródło Monaco z `/api/config`.
- `tests/` — testy aplikacji; `tests/test_course_content.py` to walidator treści (`make check`).

## Generowanie lekcji (kolejne partie treści)

Kontrakt plików jest w README.md, sekcja „Kontrakt lekcji”. Przy generowaniu:

1. Zacznij od `make new-lesson` i podmień przykładową funkcję `double` na właściwe zadanie.
2. Tekst po polsku, nazwy w kodzie po angielsku. Polecenia w trybie rozkazującym („Napisz funkcję…”),
   bez form rodzajowych w zwrotach do ucznia („zrobiłeś/zrobiłaś”).
3. Trudność rośnie w obrębie modułu; zadanie na 15–40 minut, zwykle 2–4 funkcje.
4. Teoria z przykładami, które da się uruchomić — trudniejsze miejsca krok po kroku (wartości pośrednie,
   tabelka obrotów pętli). Nie zakładaj wiedzy z dalszych modułów (moduł 10 zakłada wszystkie).
   Plan tematów modułu jest w jego `README.md` — trzymaj się go i aktualizuj.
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
10. Moduł 10 (Livecoding): 2–4 przykłady z treści zadania jako testy `@pytest.mark.public` (jawne w trakcie
    próby), reszta testów zostaje ukryta do zatwierdzenia.
11. Zakończ `make check`. Gdy coś nie przechodzi, popraw treść lekcji, a nie walidator.
12. Publikacja (tylko na prośbę autora): `git add course` → commit → `git push`. Znajomi pobiorą lekcje
    przyciskiem w Ustawieniach; zmiany w `app/*.py`, `main.py` albo zależnościach wymagają u nich restartu.

## Konwencje

- Zależności przez `uv add` (Python 3.14); żadnego pip ani npm.
- Moduł 07 (async): testy wywołują kod przez `asyncio.run()` — bez pytest-asyncio.
- Moduł 08 (FastAPI): testy przez `fastapi.testclient.TestClient` (zależność `httpx2` już jest).
- Nazwy folderów: `NN-slug`, tylko ASCII (`petle`, nie `pętle`). Zmiana sluga gubi postęp lekcji.
