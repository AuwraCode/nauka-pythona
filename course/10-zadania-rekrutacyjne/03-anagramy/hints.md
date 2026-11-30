## Podpowiedź 1

Dwa napisy są anagramami wtedy i tylko wtedy, gdy po ujednoliceniu (małe litery, bez spacji)
i posortowaniu znaków dają to samo: `sorted("tok")` → `['k', 'o', 't']`, dokładnie tak jak dla „kot”.
Taki posortowany napis to „podpis” słowa — wspólny dla całej grupy anagramów.

## Podpowiedź 2

Do grupowania użyj słownika: kluczem jest podpis (`"".join(sorted(...))` albo krotka znaków),
a wartością lista słów z tej grupy. `groups.setdefault(key, []).append(word)` założy pustą listę,
gdy klucza jeszcze nie ma, i dopisze do niej słowo.

## Podpowiedź 3

Słownik pamięta kolejność wstawiania kluczy, więc `list(groups.values())` od razu daje grupy
w kolejności pierwszego wystąpienia. Typy sprawdź przez `isinstance` — listę przed pętlą, a każde
słowo w pętli. Każde słowo sortujesz raz, więc całość to O(n · k log k).
