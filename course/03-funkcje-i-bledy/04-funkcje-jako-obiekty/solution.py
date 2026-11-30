# Rozwiązanie wzorcowe — funkcje jako obiekty.

from collections.abc import Callable

# Słownik funkcji zamiast łańcucha if/elif: klucz to nazwa operacji, wartość — funkcja.
# Wbudowane max i min pasują tu bez żadnej przeróbki, bo też przyjmują dwa argumenty.
OPERATIONS = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": lambda a, b: a / b,  # dzielenie przez zero: ZeroDivisionError zgłosi sam Python
    "max": max,
    "min": min,
}


def is_number(value):
    """True dla int i float, ale nie dla bool."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def apply_operation(a: float, op: str, b: float) -> float:
    """Wykonuje operację op na a i b: apply_operation(2, "+", 3) -> 5."""
    if not is_number(a) or not is_number(b):
        raise TypeError("a i b muszą być liczbami")
    if not isinstance(op, str):
        raise TypeError(f"op musi być napisem, a jest typu {type(op).__name__}")
    operation = OPERATIONS.get(op)
    if operation is None:
        raise ValueError(f"nieznana operacja: {op!r}")
    return operation(a, b)  # wywołujemy funkcję wyjętą ze słownika


def sort_words(words: list[str]) -> list[str]:
    """Zwraca nową listę: najdłuższe słowa najpierw, przy równej długości alfabetycznie."""
    for word in words:  # dla None pętla sama zgłosi TypeError
        if not isinstance(word, str):
            raise TypeError(f"każde słowo musi być napisem, a {word!r} jest typu {type(word).__name__}")
    # Minus odwraca kolejność samej długości; nazwy zostają rosnąco. sorted() jest stabilne,
    # więc słowa o identycznym kluczu zostają w kolejności z wejścia.
    return sorted(words, key=lambda word: (-len(word), word.lower()))


def filter_map(items: list, predicate: Callable, transform: Callable) -> list:
    """Zwraca transform(x) dla każdego x z items, dla którego predicate(x) jest prawdziwe."""
    if not callable(predicate) or not callable(transform):
        raise TypeError("predicate i transform muszą być funkcjami")
    # filter wybiera elementy, map przerabia wybrane; list() wymusza obliczenie wyników.
    return list(map(transform, filter(predicate, items)))


def pipeline(*funcs: Callable) -> Callable:
    """Zwraca funkcję, która przepuszcza wartość przez wszystkie funkcje od lewej do prawej."""
    for func in funcs:
        if not callable(func):
            raise TypeError(f"{func!r} nie jest funkcją")

    def run(value):
        for func in funcs:  # funcs zapamiętane w domknięciu
            value = func(value)
        return value  # bez funkcji pętla się nie wykona — wartość wraca bez zmian

    return run
