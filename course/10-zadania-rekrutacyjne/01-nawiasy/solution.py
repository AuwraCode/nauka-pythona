# Rozwiązanie wzorcowe — nawiasy. Czas O(n), pamięć O(n) na stos.

OPENING = "([{"
CLOSING = ")]}"  # ten sam porządek co OPENING: CLOSING[i] zamyka OPENING[i]


def first_error_index(text):
    """Zwraca indeks pierwszego błędu w nawiasach albo -1."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    stack = []  # indeksy otwartych, jeszcze niezamkniętych nawiasów
    for index, char in enumerate(text):
        if char in OPENING:
            stack.append(index)
        elif char in CLOSING:
            expected_opening = OPENING[CLOSING.index(char)]
            if not stack or text[stack[-1]] != expected_opening:
                return index
            stack.pop()
    # Na dnie stosu leży najwcześniejszy niezamknięty nawias.
    return stack[0] if stack else -1


def is_balanced(text):
    """Zwraca True, jeśli nawiasy (), [] i {} są poprawnie sparowane."""
    return first_error_index(text) == -1
