# Najdłuższy fragment bez powtórzeń — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu, O(k) pamięci (k — liczba różnych znaków w napisie).


def longest_unique(text):
    """Zwraca pierwszy najdłuższy spójny fragment text, w którym żaden znak się nie powtarza."""
    # Okno przesuwne text[start:index + 1] zawsze ma same różne znaki.
    # last_seen pamięta, pod jakim indeksem każdy znak wystąpił ostatnio.
    last_seen = {}
    start = 0
    best_start, best_length = 0, 0
    for index, char in enumerate(text):
        # Znak jest już w oknie? Początek przeskakuje tuż za jego poprzednie wystąpienie.
        # Wystąpienie sprzed start leży poza oknem i niczego nie zmienia (tak jest w "abba").
        if last_seen.get(char, -1) >= start:
            start = last_seen[char] + 1
        last_seen[char] = index
        length = index - start + 1
        # Tylko „>”, nie „>=”: przy remisie zostaje fragment znaleziony wcześniej.
        if length > best_length:
            best_start, best_length = start, length
    return text[best_start:best_start + best_length]
