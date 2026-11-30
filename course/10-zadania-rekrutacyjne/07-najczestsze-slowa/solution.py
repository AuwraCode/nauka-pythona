# Rozwiązanie wzorcowe — najczęstsze słowa.
# count_words: jedno przejście po tekście, O(n) dla tekstu długości n.
# top_words: zliczanie O(n) i sortowanie m różnych słów O(m log m).

from collections import Counter


def _words(text):
    """Lista słów z tekstu: ciągi liter (str.isalpha), zapisane małymi literami."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    # Każdy znak, który nie jest literą (cyfra, przecinek, podkreślnik…), zamieniamy na spację,
    # a split() bez argumentu dzieli po dowolnej liczbie białych znaków.
    cleaned = "".join(char if char.isalpha() else " " for char in text.lower())
    return cleaned.split()


def count_words(text):
    """Zwraca słownik {słowo: liczba wystąpień}."""
    return dict(Counter(_words(text)))


def top_words(text, k):
    """Zwraca k najczęstszych słów jako krotki (słowo, liczba); remisy rosnąco według słowa."""
    if not isinstance(k, int):
        raise TypeError(f"k musi być liczbą całkowitą, a jest typu {type(k).__name__}")
    if k < 0:
        raise ValueError(f"k nie może być ujemne, a jest {k}")
    counts = Counter(_words(text))
    # Klucz sortowania: najpierw malejąco po liczbie (stąd minus), przy remisie rosnąco po słowie.
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:k]
