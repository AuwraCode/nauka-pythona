# Zera na koniec — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu i O(1) dodatkowej pamięci.


def move_zeros(numbers):
    """Przestawia w miejscu wszystkie zera na koniec listy; reszta zachowuje kolejność.

    Funkcja zmienia listę, którą dostała, więc — jak sort() — niczego nie zwraca (None).
    """
    # Dwa wskaźniki: i czyta kolejne elementy, a write pokazuje miejsce dla następnej
    # liczby różnej od zera. write nigdy nie wyprzedza i, więc nadpisujemy tylko
    # elementy, które już przeczytaliśmy.
    write = 0
    for i in range(len(numbers)):
        if numbers[i] != 0:
            numbers[write] = numbers[i]
            write += 1
    # Liczby różne od zera stoją już na początku, w dawnej kolejności.
    # Na wszystkich miejscach od write do końca powinny być zera.
    for i in range(write, len(numbers)):
        numbers[i] = 0
