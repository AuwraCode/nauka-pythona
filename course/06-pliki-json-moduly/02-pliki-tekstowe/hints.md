## Podpowiedź 1

Zacznij od funkcji pomocniczych — to kilka `if`-ów z `raise`. W `check_note` sprawdź typ przed treścią
(liczba nie ma metody `strip()`), a pustą notatkę rozpoznasz po `not note.strip()`. Potem wywołuj je na
początku pozostałych funkcji. W `save_notes` przejdź pętlą po wszystkich notatkach i sprawdź każdą,
zanim w ogóle otworzysz plik.

## Podpowiedź 2

Zapis: `with open(path, "w", encoding="utf-8") as file:` i w pętli `file.write(note + "\n")`.
Odczyt: `for line in file:`, potem `text = line.strip()` — warunek `if text:` decyduje, czy notatka trafia
do listy. W `search_notes` zamień zwykłą pętlę na `for number, line in enumerate(file, start=1):`
i sprawdzaj `phrase.lower() in text.lower()`; do wyniku dopisuj krotkę `(number, text)`.

## Podpowiedź 3

W `add_note` najpierw `check_path` i `check_note`. Potem, jeśli `path.exists()`, wczytaj treść przez
`path.read_text(encoding="utf-8")` i zapamiętaj w zmiennej, czy treść jest niepusta i **nie** kończy się
`"\n"` (`content.endswith("\n")`). Dopiero wtedy otwórz plik w trybie `"a"`: jeśli trzeba, zapisz
najpierw samo `"\n"`, a potem notatkę z `"\n"` na końcu.
