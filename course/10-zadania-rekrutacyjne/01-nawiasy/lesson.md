# Nawiasy

Klasyk rozmów rekrutacyjnych: sprawdź, czy nawiasy w tekście są poprawnie sparowane i zagnieżdżone.

Bierzemy pod uwagę trzy rodzaje nawiasów: `()`, `[]` i `{}`. Wszystkie inne znaki ignorujemy.

| tekst | wynik | dlaczego |
|---|---|---|
| `"(a[b]{c})"` | poprawny | każdy nawias zamyka się w odpowiedniej kolejności |
| `"([)]"` | niepoprawny | `)` zamyka nawias, choć ostatni otwarty to `[` |
| `"(("` | niepoprawny | nawiasy nie zostały zamknięte |
| `")("` | niepoprawny | zamknięcie przed otwarciem |

## Zadanie

1. **`is_balanced(text)`** — `True`, jeśli wszystkie nawiasy są poprawnie sparowane i zagnieżdżone.
   Pusty napis i tekst bez nawiasów → `True`.
2. **`first_error_index(text)`** — indeks pierwszego miejsca, które psuje poprawność, albo `-1`,
   jeśli wszystko jest w porządku:
   - nawias zamykający, który nie pasuje do ostatniego otwartego (albo nie ma żadnego otwartego)
     → indeks tego nawiasu zamykającego: `first_error_index("(]")` → `1`, `first_error_index("a)")` → `1`;
   - tekst się skończył, a niektóre nawiasy zostały otwarte → indeks **najwcześniejszego**
     niezamkniętego nawiasu: `first_error_index("x(()")` → `1`.

Dla argumentu, który nie jest napisem, obie funkcje zgłaszają `TypeError`.

Na rozmowie powiedz na głos, jakiej struktury danych używasz i jaka jest złożoność
czasowa rozwiązania.
