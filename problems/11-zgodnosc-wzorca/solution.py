# Zgodność wzorca — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu i pamięci, gdzie n to długość text.


def matches_pattern(pattern, text):
    """Sprawdza, czy słowa z text pasują do wzorca liter pattern."""
    words = text.split()
    if len(words) != len(pattern):
        return False  # zip po cichu uciąłby dłuższą stronę, więc długości sprawdzamy osobno
    # Przypisanie musi działać w obie strony, dlatego są dwa słowniki. Sam word_for
    # przepuściłby "ab" i "bum bum": a -> bum, b -> bum, a żadna litera nie zmienia słowa.
    word_for = {}  # litera -> słowo
    letter_for = {}  # słowo -> litera
    for letter, word in zip(pattern, words):
        if letter in word_for and word_for[letter] != word:
            return False  # ta litera oznaczała już inne słowo
        if word in letter_for and letter_for[word] != letter:
            return False  # to słowo ma już inną literę
        word_for[letter] = word
        letter_for[word] = letter
    return True
