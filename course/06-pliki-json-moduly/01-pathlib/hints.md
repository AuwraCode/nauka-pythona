## Podpowiedź 1

Zacznij od `check_folder` — to trzy `if`-y, każdy z własnym `raise`, w tej kolejności: typ
(`isinstance(folder, Path)`), istnienie (`folder.exists()`), rodzaj (`folder.is_dir()`).
Dla nieistniejącej ścieżki `is_dir()` też zwraca `False`, dlatego `exists()` musi być wcześniej.
Potem wywołaj `check_folder(folder)` w pierwszej linii każdej z trzech funkcji.

## Podpowiedź 2

W `list_files` najpierw sprawdź `suffix` (typ, potem kropka na początku), a dopiero potem przejdź pętlą
po `folder.iterdir()`. Pomiń wszystko, co nie jest plikiem (`if not path.is_file(): continue`), a nazwę
`path.name` dopisz do listy, gdy `suffix is None` albo `path.suffix.lower() == suffix.lower()`.
Na końcu zwróć `sorted(...)`.

## Podpowiedź 3

`find_files` i `count_by_suffix` korzystają z `folder.rglob(...)` — pierwsza z wzorcem z argumentu,
druga z `"*"`. W obu zostaw tylko ścieżki, dla których `path.is_file()` jest prawdą. W `find_files` zamień
każdą na względną przez `path.relative_to(folder)` i posortuj listę. W `count_by_suffix` zliczaj jak
w lekcji o słownikach: klucz to `path.suffix.lower()`, a licznik rośnie przez `counts.get(key, 0) + 1`.
