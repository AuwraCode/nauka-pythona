# Rozwiązanie wzorcowe — słowniki.

PUNCTUATION = ".,!?;:"


def count_words(text):
    """Zwraca słownik: słowo (małymi literami, bez interpunkcji na brzegach) -> liczba wystąpień."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    counts = {}
    for raw in text.lower().split():
        word = raw.strip(PUNCTUATION)
        if not word:  # kawałek złożony z samej interpunkcji, np. "!"
            continue
        counts[word] = counts.get(word, 0) + 1  # brak klucza = dotąd 0 wystąpień
    return counts


def invert(mapping):
    """Zwraca nowy słownik z zamienionymi kluczami i wartościami."""
    if not isinstance(mapping, dict):
        raise TypeError(f"mapping musi być słownikiem, a jest typu {type(mapping).__name__}")
    result = {}
    for key, value in mapping.items():
        # Dla wartości, która nie może być kluczem (np. listy), już `in` zgłosi TypeError.
        if value in result:
            raise ValueError(f"wartość {value!r} występuje więcej niż raz")
        result[value] = key
    return result


def update_stock(stock, changes):
    """Zwraca nowy stan magazynu po naniesieniu zmian; stock i changes zostają bez zmian."""
    if not isinstance(stock, dict) or not isinstance(changes, dict):
        raise TypeError("stock i changes muszą być słownikami")
    result = stock.copy()  # zmiany nanosimy na kopię — także gdy w połowie poleci ValueError
    for product, change in changes.items():
        new_amount = result.get(product, 0) + change  # nowy produkt startuje od 0
        if new_amount < 0:
            raise ValueError(f"brakuje produktu {product!r}: stan spadłby do {new_amount}")
        if new_amount == 0:
            result.pop(product, None)  # pop z domyślną wartością nie zgłasza KeyError
        else:
            result[product] = new_amount
    return result
