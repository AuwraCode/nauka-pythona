# Scalanie posortowanych list — rozwiązanie wzorcowe.
# Złożoność: O(n + m) czasu i pamięci, gdzie n i m to długości list (wynik ma n + m elementów).


def merge_sorted(left, right):
    """Zwraca nową posortowaną listę ze wszystkimi elementami dwóch posortowanych list."""
    merged = []
    i, j = 0, 0  # dwa wskaźniki: pierwszy element left i right, którego jeszcze nie wzięto
    # Dopóki obie listy mają elementy, bierzemy mniejszy z dwóch „czołowych”.
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    # Jedna z list się skończyła. Reszta drugiej jest posortowana i nie mniejsza od
    # niczego w merged, więc wystarczy ją dokleić (pusty wycinek niczego nie doda).
    merged.extend(left[i:])
    merged.extend(right[j:])
    # merged to nowa lista — left i right zostają bez zmian.
    return merged
