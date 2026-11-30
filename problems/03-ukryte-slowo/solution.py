# Ukryte słowo — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu i O(1) pamięci, gdzie n to długość text.


def is_subsequence(word, text):
    """Sprawdza, czy litery word występują w text w tej samej kolejności."""
    # Dwa wskaźniki: pętla idzie po znakach text, a found mówi, ile pierwszych liter
    # word już się znalazło — czyli że teraz szukamy litery word[found].
    found = 0
    for char in text:
        # Warunek found < len(word) chroni przed IndexError, gdy całe słowo już jest.
        if found < len(word) and char == word[found]:
            # Bierzemy pierwszy pasujący znak: wcześniejsze dopasowanie nigdy nie
            # szkodzi, bo zostawia więcej tekstu na kolejne litery.
            found += 1
    # Puste słowo: found == 0 == len(word), więc wynik to True.
    return found == len(word)
