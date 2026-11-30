# Nauka Pythona

Lokalna aplikacja do nauki Pythona w stylu boot.dev: teoria po lewej, edytor po prawej, testy pytest
jednym skrótem, postęp zapisywany na Twoim komputerze. Do tego problemy algorytmiczne z poziomami
trudności i zadania układane przez Claude z tego, co już umiesz. Bez kont i bez logowania — działa
na Windowsie, macOS i Linuksie.

## Instalacja

Potrzebne są dwa programy: **git** (pobiera kurs i aktualizacje) i **uv** (Python razem z bibliotekami —
sam ściągnie odpowiednią wersję Pythona).

**Windows** (PowerShell):

```powershell
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
```

Po instalacji zamknij i otwórz PowerShell ponownie, żeby nowe polecenia były widoczne.

**macOS:** `brew install git uv` · **Linux:** git z menedżera pakietów, uv:
`curl -LsSf https://astral.sh/uv/install.sh | sh`

Potem, w dowolnym folderze:

```bash
git clone https://github.com/AuwraCode/nauka-pythona.git
cd nauka-pythona
uv run main.py
```

Otwórz w przeglądarce **http://127.0.0.1:8765**. Za pierwszym razem start trwa dłużej, bo uv instaluje
Pythona i biblioteki. Aplikację zatrzymasz w oknie terminala przez **Ctrl+C**, a uruchomisz ponownie
tym samym `uv run main.py` (w folderze `nauka-pythona`).

## Klucz API: „Wyjaśnij mój błąd” i zadania od AI (opcjonalnie)

Dwie funkcje korzystają z Claude: przycisk **„Wyjaśnij mój błąd”** (wyjaśnienie po polsku, gdy testy nie
przechodzą) i **Zadania od AI** (nowe zadanie z przerobionego materiału). Do nich potrzebny jest własny
klucz Anthropic API — cała reszta aplikacji działa bez niego.

1. Utwórz klucz na [console.anthropic.com](https://console.anthropic.com/settings/keys) (API Keys).
2. W aplikacji kliknij **Ustawienia** (górny pasek), wklej klucz i **Zapisz**.
3. **Sprawdź klucz** — nic nie kosztuje. Wyjaśnienie błędu kosztuje zwykle kilka centów, ułożenie
   zadania od AI — kilkadziesiąt.

Klucz zostaje na Twoim komputerze, w pliku `data/anthropic_api_key` — ten folder nie trafia do
repozytorium. Strona nie pokazuje go potem w całości. Zamiast Ustawień można też ustawić zmienną
środowiskową `ANTHROPIC_API_KEY` (ma pierwszeństwo), a model zmienić przez `LEARN_AI_MODEL`
(domyślnie `claude-opus-5-5`, tańszy np. `claude-sonnet-5-5`).

Przy „Wyjaśnij mój błąd” Claude dostaje treść ćwiczenia, Twój kod i wyniki testów — **nigdy** rozwiązanie
wzorcowe, więc nie może go zdradzić. W Livecodingu przycisku nie ma. Przy zadaniach od AI Claude dostaje
tytuły i tematy Twoich zaliczonych lekcji (i listę jeszcze nieprzerobionych, żeby z nich nie korzystał).

## Aktualizacje (nowe lekcje)

**Ustawienia → Sprawdź aktualizacje → Pobierz aktualizację.** Nowe lekcje pojawiają się od razu na liście;
jeśli aktualizacja zmienia kod aplikacji, strona poprosi o restart serwera (Ctrl+C i `uv run main.py`).
Twój postęp i klucz zostają bez zmian. To samo z terminala: `git pull` (albo `make update`).

## Co potrafi

- **Menu główne**: seria dni nauki (obecna i najdłuższa), mapa aktywności z ostatniego pół roku, następna
  lekcja, postęp w kursie, problemach, zadaniach od AI i Livecodingu, ostatnio zaliczone ćwiczenia.
- **Kurs**: moduły i lekcje z oznaczeniem zaliczonych i licznikiem.
- **Lekcja**: teoria z przykładami krok po kroku i sekcją „Typowe błędy”, edytor i „Uruchom testy” (**⌘↵** /
  **Ctrl+Enter**). Testy działają w osobnym procesie z limitem 10 s.
- **Czytelny feedback przy błędzie**: wywołanie funkcji oraz **Oczekiwano / Otrzymano** jedno pod drugim,
  z podświetloną różnicą; przy wyjątku w Twoim kodzie przycisk przenosi do linii, w której poleciał;
  **„Wyjaśnij mój błąd”** (Claude, opcjonalnie).
- **Autozapis**: kod z edytora zapisuje się sam. „Przywróć kod startowy” cofniesz przez **⌘Z** / **Ctrl+Z**.
- **Zaliczenie** = wszystkie testy na zielono; pojawia się „Następna lekcja”.
- **Podpowiedzi** odkrywane po jednej. **Rozwiązanie wzorcowe** odblokowuje się dopiero po zaliczeniu,
  a „Porównaj z moim kodem” pokazuje różnice obok siebie.
- **Problemy**: 30 zadań algorytmicznych jak na rozmowach technicznych — łatwe, średnie i trudne — z tematami
  (tablice, słowniki, stos, programowanie dynamiczne, grafy…), filtrami i dopiskiem „Przyda się”, po którym
  module kursu problem jest w zasięgu. Rozwiązuje się je jak lekcje: podpowiedzi, rozwiązanie po zaliczeniu.
- **Zadania od AI**: wybierasz poziom trudności, a Claude układa nowe zadanie wyłącznie z zaliczonych lekcji.
  Zanim je zobaczysz, aplikacja sprawdza testami, że rozwiązanie wzorcowe przechodzi, a kod startowy nie;
  gdy coś się nie zgadza, Claude dostaje raport i poprawia zadanie. Trwa to zwykle 20–60 sekund.
- **Livecoding**: losowe zadanie z modułu 10 (najpierw niezaliczone), 30 minut, bez podpowiedzi.
  W trakcie — jawne testy przykładowe; pełny zestaw z testami ukrytymi po „Zatwierdź”. Historia prób
  na ekranie startowym.

## Polecenia

`make` działa na macOS i Linuksie; na Windowsie użyj kolumny `uv run`.

| Co | make | uv run (każdy system) |
|---|---|---|
| uruchom aplikację | `make run` | `uv run main.py` |
| wszystkie testy | `make test` | `uv run pytest` |
| walidacja treści (lekcje i problemy) | `make check` | `uv run pytest tests/test_course_content.py tests/test_problems_content.py` |
| szkielet nowej lekcji | `make new-lesson MODULE=02 SLUG=listy TITLE="Listy"` | `uv run python scripts/new_lesson.py 02 listy --title "Listy"` |
| aktualizacja | `make update` | `git pull` |
| Monaco offline | `make vendor` | — (na Windowsie edytor ładuje się z internetu) |

Zmienne środowiskowe (opcjonalne): `LEARN_PORT` — port serwera, `LEARN_DB` — ścieżka do bazy z postępem.

## Dla autora: nowe lekcje i publikacja

1. `make new-lesson MODULE=02 SLUG=listy TITLE="Listy"` — tworzy `course/02-struktury-danych/01-listy/`
   z 5 plikami. Szkielet od razu przechodzi walidację; podmień przykładową funkcję na właściwe zadanie.
   Przy generowaniu treści przez Claude Code wystarczy poprosić o lekcje do modułu — zasady są w `CLAUDE.md`.
2. `make check` — sprawdza strukturę oraz to, że rozwiązanie wzorcowe przechodzi testy, a starter je oblewa.
   Pilnuje też zasad treści: zwrotów bez form rodzajowych, 3–5 par ❌ / ✅ w „Typowych błędach”, komunikatów
   asercji i linii w przykładach kodu do 72 znaków (tyle mieści kolumna teorii).
3. Odśwież przeglądarkę — restart serwera nie jest potrzebny.
4. Publikacja: `git add course problems && git commit -m "Moduł 02: listy" && git push`. Inni pobiorą
   lekcje przyciskiem w Ustawieniach.

**Problemy** dodajesz jako folder `problems/NN-slug/` (treść `problem.md`, `meta.toml` z poziomem trudności,
tematami i modułem, po którym problem jest do zrobienia, oraz te same pliki co lekcja). Kontrakt jest
w `problems/README.md`, a `make check` sprawdza problemy razem z lekcjami.

Nowy moduł to folder z `README.md` (pierwsza linia `# NN — Nazwa`, dalej plan tematów) i ikoną `icon.svg`.
Ikona to rysunek liniowy na siatce `viewBox="0 0 24 24"`: linia 2 px, kolory `#6aa8e0` z akcentem `#ffd43b`,
bez skryptów i odwołań do innych plików. Wzorem są ikony istniejących modułów, a `make check` je sprawdza.
Moduł bez lekcji wyświetla się jako „w przygotowaniu”. Nazwy folderów: dwie cyfry, myślnik, małe litery
ASCII i myślniki (`petle`, nie `pętle`).

### Kontrakt lekcji

| Plik | Zawartość |
|---|---|
| `lesson.md` | Pierwsza linia `# Tytuł`. Teoria z przykładami (trudniejsze miejsca krok po kroku), sekcja `## Typowe błędy` (pary ❌ / ✅ z wyjaśnieniem; pomijana w module 10), na końcu `## Zadanie` z dokładnym opisem zachowania funkcji — także dla przypadków brzegowych (np. „dla `None` zgłoś `TypeError`”). |
| `starter.py` | Sygnatury funkcji z docstringami, `# TODO` i `pass`. Musi się importować i oblewać testy na asercjach. |
| `test_solution.py` | Importuje kod przez `from solution import ...`. Dla każdej funkcji: przypadki typowe, wartości graniczne, pusty input, `None`, zły typ (`pytest.raises`). Najlepiej z `@pytest.mark.parametrize`. Asercje w kolejności **wynik po lewej, oczekiwane po prawej** i z komunikatem `f"{wywołanie} powinno zwrócić {expected!r}, a zwróciło {result!r}"` — z nich aplikacja buduje widok „Oczekiwano / Otrzymano”. |
| `hints.md` | 2–3 podpowiedzi, każda zaczyna się od nagłówka `## Podpowiedź N`. Od ogólnej idei do prawie-kodu, nigdy pełne rozwiązanie. |
| `solution.py` | Czyste, skomentowane rozwiązanie wzorcowe, które przechodzi wszystkie testy. |

Zasady treści: tekst po polsku, nazwy w kodzie po angielsku, polecenia w trybie rozkazującym; zadanie na
15–40 minut, trudność rośnie w module; zadania to funkcje (bez `input()` i kodu wykonywanego przy imporcie).

**Lekcje, w których piszesz testy** (moduł 05 i lekcja 08-07) mają odwrócony układ: kod z edytora to testy,
a `test_solution.py` uruchamia je na poprawnej implementacji i jej celowo zepsutych kopiach — szczegóły
w `course/05-testy-pytest/README.md`.

**Zadania do Livecodingu (moduł 10)** dodajesz tak samo, z jednym wymogiem: 2–4 przykłady z treści zadania
oznacz jako testy jawne dekoratorem `@pytest.mark.public`. `make check` pilnuje, żeby były i jawne, i ukryte.

## Postęp

- Postęp (zaliczenia lekcji i problemów, podpowiedzi, wersje robocze kodu, dni aktywności, historia
  Livecodingu i zadania od AI) leży w `data/progress.db`. Reset: zatrzymaj serwer i usuń (albo przenieś)
  ten plik.
- ID lekcji to nazwy folderów **bez numerów** (np. `podstawy/zmienne`) — numerację można zmieniać,
  ale zmiana nazwy folderu zgubi postęp tej lekcji.

## Bezpieczeństwo

- **Kod nie działa w piaskownicy** — uruchamia się z Twoimi uprawnieniami. Chronią go limit czasu
  i izolacja katalogu; nie trafiają do niego też zmienne środowiskowe serwera (np. klucz API).
  Foldery lekcji to także kod, więc dodawaj tylko zaufane. Testy i rozwiązanie zadania od AI napisał
  model — uruchamiają się tak samo jak lekcje (osobny proces, limit czasu, katalog tymczasowy).
- Serwer nasłuchuje wyłącznie na `127.0.0.1`, przyjmuje tylko nagłówek `Host` z `127.0.0.1`/`localhost`,
  a każde żądanie inne niż GET musi mieć nagłówek `X-Learn: 1` — obca strona otwarta w przeglądarce
  nie uruchomi kodu ani nie zmieni ustawień.
- Klucze API nie trafiają do repozytorium: `data/` i pliki `.env*` / `.envrc` są w `.gitignore`.

## Struktura

```
main.py              start serwera (uvicorn, tylko 127.0.0.1)
app/course.py        odczyt kursu z folderu course/ i problemów z folderu problems/
app/runner.py        uruchamianie pytesta na Twoim kodzie (+ dane do „Oczekiwano / Otrzymano”)
app/explain.py       „Wyjaśnij mój błąd” — pytanie do Claude
app/generator.py     zadania od AI: prośba do Claude i kontrola zadania testami
app/content_rules.py zasady treści wspólne dla make check i zadań od AI
app/settings.py      klucz API wklejony w Ustawieniach
app/updates.py       aktualizacje z GitHuba (git fetch / pull)
app/db.py            SQLite: postęp, wersje robocze, aktywność, historia Livecodingu, zadania od AI
app/server.py        API (FastAPI) i serwowanie frontendu
app/static/          frontend: HTML + JS (+ vendor/monaco po `make vendor`)
course/              treść kursu — moduły (README.md, icon.svg) i lekcje
problems/            problemy z zakładki „Problemy” (kontrakt w problems/README.md)
scripts/             make vendor, make new-lesson
tests/               testy aplikacji i walidacja treści
data/                Twój postęp i klucz API (tworzy się sam, poza gitem)
CLAUDE.md            zasady dla Claude Code przy generowaniu kolejnych lekcji
```
