## Podpowiedź 1

`line.strip().split(maxsplit=4)` dzieli linię najwyżej na pięć części: cztery pierwsze pola
i całą resztę jako komunikat — razem ze spacjami w środku. Mniej niż pięć części oznacza zły format.
Datę i godzinę sprawdzisz wyrażeniem regularnym, np. `re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date)`.

## Podpowiedź 2

Obie funkcje analizujące potrzebują tego samego: listy słowników z niepustych linii. Wydziel to do
funkcji pomocniczej — `log_text.splitlines()` dzieli tekst na linie, a `if line.strip()` pominie puste.
Klucz godziny złożysz z daty i dwóch pierwszych znaków godziny: `f"{date} {time[:2]}:00"`.

## Podpowiedź 3

Do zliczania użyj `collections.Counter`. `Counter.most_common(n)` zwraca `n` par `(klucz, liczba)`
od największej liczby, a przy remisie zostawia kolejność pierwszego wystąpienia — dokładnie tak,
jak wymaga `top_ips`. Typ i znak `n` sprawdź przed liczeniem.
