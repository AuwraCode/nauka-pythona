## Podpowiedź 1

Zagnieżdżenie może być dowolnie głębokie, więc naturalne jest rozwiązanie rekurencyjne: element,
który jest listą (`isinstance(item, list)`), spłaszczasz tą samą funkcją, a każdy inny dopisujesz
do wyniku. Rekurencja kończy się sama na elementach, które nie są listami.

## Podpowiedź 2

Zamiast sklejać listy zwracane z każdego poziomu, przekaż w dół jedną listę wynikową i dopisuj do
niej przez `append` — tak nie kopiujesz elementów wiele razy. Sprawdzenie typu argumentu zrób raz,
w funkcji głównej, a rekurencję wydziel do funkcji pomocniczej.

## Podpowiedź 3

W `flatten_dict` funkcja pomocnicza dostaje słownik, prefiks klucza (na najwyższym poziomie `None`)
i słownik wynikowy. Pełny klucz to `key` albo `f"{prefix}{sep}{key}"`. Gdy wartość jest słownikiem,
zejdź w głąb z nowym prefiksem; w przeciwnym razie przed zapisem sprawdź, czy pełnego klucza nie ma
już w wyniku — jeśli jest, to konflikt (`ValueError`).
