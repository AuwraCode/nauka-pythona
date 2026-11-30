# Najkrótsze okno — rozwiązanie wzorcowe.
# Złożoność: O(n + m) czasu (n = len(text), m = len(letters)), O(k) pamięci na licznik
# różnych znaków.

from collections import Counter


def min_window(text, letters):
    """Zwraca najkrótszy fragment text zawierający wszystkie znaki letters (z powtórzeniami)."""
    if not letters:
        return ""
    need = Counter(letters)  # ilu sztuk znaku brakuje w oknie; ujemna wartość = nadmiar
    missing = len(letters)  # ilu znaków (z powtórzeniami) brakuje łącznie
    best_start, best_length = 0, len(text) + 1  # długość ponad len(text) = nic nie znaleziono
    left = 0
    for right, char in enumerate(text):
        # Rozszerzamy okno o text[right].
        if need[char] > 0:
            missing -= 1  # ten znak był jeszcze potrzebny
        need[char] -= 1
        # Okno text[left:right + 1] wystarcza — zwężamy je z lewej, póki to możliwe.
        while missing == 0:
            if right - left + 1 < best_length:  # tylko krótsze: przy remisie wygrywa wcześniejsze
                best_start, best_length = left, right - left + 1
            need[text[left]] += 1
            if need[text[left]] > 0:
                missing += 1  # oddaliśmy znak, którego teraz zabraknie
            left += 1
    if best_length > len(text):
        return ""
    return text[best_start : best_start + best_length]
