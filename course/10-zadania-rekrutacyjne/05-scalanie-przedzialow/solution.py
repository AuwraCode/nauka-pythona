# Rozwiązanie wzorcowe — scalanie przedziałów.
# merge_intervals: sortowanie O(n log n) i jedno przejście O(n), razem O(n log n).
# free_slots: scalenie O(n log n) i jedno przejście po scalonych przedziałach.


def merge_intervals(intervals):
    """Scala nakładające się i stykające przedziały; wynik jest posortowany według początku."""
    if not isinstance(intervals, list):
        raise TypeError(f"intervals musi być listą, a jest typu {type(intervals).__name__}")
    for start, end in intervals:
        if start > end:
            raise ValueError(f"przedział ({start}, {end}): początek jest większy niż koniec")
    merged = []
    for start, end in sorted(intervals):  # sorted tworzy nową listę — wejście zostaje bez zmian
        if merged and start <= merged[-1][1]:  # nakłada się albo styka z ostatnim scalonym
            last_start, last_end = merged[-1]
            # max, bo bieżący przedział może w całości leżeć w poprzednim: (1, 10) i (2, 5).
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))
    return merged


def free_slots(busy, day_start, day_end):
    """Zwraca wolne okna (start, end) w dniu od day_start do day_end."""
    if day_start > day_end:
        raise ValueError(f"dzień ({day_start}, {day_end}): początek jest większy niż koniec")
    slots = []
    current = day_start  # od tej chwili dzień jest (na razie) wolny
    for start, end in merge_intervals(busy):
        if start < day_start or end > day_end:
            raise ValueError(f"zajęty przedział ({start}, {end}) wychodzi poza dzień")
        if start > current:  # przerwa między poprzednim zajętym terminem a tym
            slots.append((current, start))
        current = end
    if current < day_end:  # wolny koniec dnia
        slots.append((current, day_end))
    return slots
