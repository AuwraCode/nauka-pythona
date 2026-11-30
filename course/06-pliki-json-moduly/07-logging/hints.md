## Podpowiedź 1

Zacznij od `logger = logging.getLogger(__name__)` i od `parse_order`: po sprawdzeniu typu podziel linię przez
`line.split(";")` — poprawna linia daje dokładnie dwie części. Klienta obetnij przez `strip()`, a kwotę zamień
jak w lekcji o konwersjach: `float(part.strip().replace(",", "."))` — dla `"abc"` i `""` samo `float()`
zgłosi `ValueError`. Ujemną kwotę i pustego klienta odrzuć własnym `raise ValueError(...)`.

## Podpowiedź 2

`load_orders` to pętla `for number, line in enumerate(file, start=1):` z dwoma licznikami (lista zamówień
i liczba pominiętych linii). Przed pętlą `logger.info("Wczytuję zamówienia z pliku %s", path.name)`, po pętli
podsumowanie. W środku: puste linie pomiń przez `continue`, a `parse_order(text)` umieść w `try` —
w `except ValueError:` zwiększ licznik i wywołaj `logger.warning("Pominięto linię %d: %r", number, text)`.
Poprawną linię zaloguj przez `logger.debug(...)` ze znacznikiem `%.2f` dla kwoty.

## Podpowiedź 3

W `total_amount` wywołanie `load_orders(path)` umieść w `try`, a w `except FileNotFoundError:` (nie
`except Exception:` — `TypeError` ma przejść dalej) wywołaj `logger.exception(...)` z nazwą pliku i zwróć
`0.0`. Sumę policzysz przez `sum(amount for _, amount in orders)` i zaokrąglisz `round(..., 2)`.
