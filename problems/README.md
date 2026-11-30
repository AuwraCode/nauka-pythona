# Problemy

Zadania algorytmiczne w stylu serwisów z zadaniami na rozmowy techniczne: krótka treść, przykłady,
ograniczenia i testy. Każdy problem ma poziom trudności (łatwe, średnie, trudne), 1–3 tematy
i moduł kursu, po którym da się go rozwiązać. Zakładka „Problemy” w aplikacji pokazuje je z filtrami.

## Kontrakt problemu

Folder `problems/NN-slug/` (dwie cyfry, myślnik, małe litery ASCII). Numer ustala kolejność na liście:
najpierw łatwe, potem średnie, na końcu trudne.

| Plik | Zawartość |
|---|---|
| `problem.md` | `# Tytuł`, treść (1–3 akapity: co ma robić funkcja, nazwa i argumenty w `kodzie`, zachowanie na brzegach), `## Przykłady` (blok ```python z wywołaniami i wynikami w komentarzach `# → …`), `## Ograniczenia` (zakres danych, opcjonalnie oczekiwana złożoność). |
| `meta.toml` | `difficulty = "easy"` (`easy` / `medium` / `hard`), `tags = ["…"]` (1–3 tematy z `PROBLEM_TAGS` w `app/course.py`), `requires = "slug-modułu"` (moduł kursu, po którym problem jest do zrobienia, np. `struktury-danych`). |
| `starter.py` | Sygnatury funkcji z docstringami, `# TODO` i `pass`. Musi się importować i oblewać testy na asercjach. |
| `test_solution.py` | `from solution import …`, `@pytest.mark.parametrize`, co najmniej 6 przypadków: przykłady z treści, brzegi (pusty input, jeden element, duplikaty, wartości ujemne — co ma sens) i przypadki „podchwytliwe”. Asercje z komunikatem `f"{wywołanie} powinno zwrócić {expected!r}, a zwróciło {result!r}"`, wynik po lewej. |
| `hints.md` | 2–3 sekcje `## Podpowiedź N`: od idei do prawie-kodu, nigdy pełne rozwiązanie. |
| `solution.py` | Czyste, skomentowane rozwiązanie wzorcowe; na górze komentarz ze złożonością. |

Zasady:

- Dane wejściowe są zawsze poprawne w granicach z `## Ograniczenia` — w problemach nie sprawdzamy
  typów (to robią lekcje). Każde zachowanie sprawdzane w testach musi wynikać z treści.
- Tekst po polsku, nazwy w kodzie po angielsku, bez form rodzajowych („zrobiłeś/zrobiłaś”).
- Linie w blokach kodu w `problem.md` i `hints.md` mają najwyżej 72 znaki.
- Rozwiązanie wzorcowe korzysta tylko z tego, co kurs przerobił do modułu z `requires`
  (plus to, co treść problemu sama krótko przedstawia, np. moduł `heapq`).
- Bez losowości, czasu i plików w testach. Wartości oczekiwane licz rozwiązaniem wzorcowym.

Sprawdzenie: `make check` (albo `uv run pytest tests/test_problems_content.py`).
