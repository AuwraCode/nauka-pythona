# Kolumny arkusza — rozwiązanie wzorcowe.
# Złożoność: O(k) czasu dla obu funkcji, gdzie k to liczba liter nazwy kolumny
# (dla numerów do miliarda k ≤ 7).

A_CODE = ord("A")  # 65 — kolejne litery alfabetu mają kolejne kody


def column_name(number):
    """Zamienia numer kolumny (liczony od 1) na jej nazwę: 1 -> "A", 27 -> "AA"."""
    # Prawie system o podstawie 26, ale „cyfry” mają wartości od 1 (A) do 26 (Z),
    # bez zera. Po odjęciu 1 ostatnia litera to number % 26 (zakres 0–25, czyli A–Z),
    # a pozostałe litery opisują number // 26 — i tak dalej, aż zostanie 0.
    name = ""
    while number > 0:
        number -= 1
        name = chr(A_CODE + number % 26) + name  # nowa litera trafia na początek
        number //= 26
    return name


def column_number(name):
    """Zamienia nazwę kolumny na jej numer: "A" -> 1, "AA" -> 27."""
    # Jak czytanie liczby cyfra po cyfrze: każda kolejna litera mnoży dotychczasowy
    # wynik przez 26 i dodaje swoją wartość (A = 1, …, Z = 26).
    number = 0
    for letter in name:
        number = number * 26 + (ord(letter) - A_CODE + 1)
    return number
