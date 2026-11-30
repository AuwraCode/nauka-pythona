## Podpowiedź 1

Zacznij od dwóch fixture'ów: jeden zwraca ścieżkę `tmp_path / "todo.txt"`, drugi (korzystający
z pierwszego) tworzy `TodoList` i dodaje do niej trzy zadania. Większość testów poprosi o ten
drugi i od razu przejdzie do sprawdzania.

## Podpowiedź 2

Rozpisz zachowania na osobne testy: kolejność w `pending()`, odhaczanie przez `complete()`,
każdy z trzech `ValueError`, zapis i ponowne wczytanie. Przy zapisie sprawdź dwie rzeczy osobno:
dokładną zawartość pliku (`read_text`) oraz to, co widzi **nowy** obiekt `TodoList` utworzony
na tym samym pliku — z odhaczonym zadaniem w środku.

## Podpowiedź 3

Dwie sytuacje łatwo przeoczyć. Plik zapisany „ręcznie” w formacie z zadania:

```python
todo_path.write_text(
    "[x] Zrobione\n[ ] Do zrobienia\n", encoding="utf-8"
)
assert TodoList(todo_path).pending() == ["Do zrobienia"]
```

oraz dwie listy na dwóch różnych plikach: zadanie dodane do pierwszej nie może pojawić się
w drugiej.
