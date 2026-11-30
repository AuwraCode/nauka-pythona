# Zbiory — uzupełnij funkcje oznaczone TODO.
# Sieć znajomych to słownik: imię -> lista znajomych, np. {"Ala": ["Bartek"], "Bartek": ["Ala"]}.


def first_repeated(items):
    """Zwraca pierwszy element, który pojawia się na liście po raz drugi; bez powtórzeń -> None.

    first_repeated([3, 1, 4, 1, 3]) -> 1
    TypeError, jeśli items nie jest listą.
    """
    # TODO: zapamiętuj w zbiorze elementy, które już były
    pass


def mutual_friends(network, a, b):
    """Zwraca posortowaną listę wspólnych znajomych osób a i b.

    KeyError, jeśli a albo b nie ma w sieci; TypeError, jeśli network nie jest słownikiem.
    """
    # TODO
    pass


def suggest_friends(network, person):
    """Zwraca posortowaną listę znajomych znajomych osoby person, których jeszcze nie zna.

    Bez samej osoby i bez jej obecnych znajomych.
    KeyError, jeśli person nie ma w sieci; TypeError, jeśli network nie jest słownikiem.
    """
    # TODO
    pass
