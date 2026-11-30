# Rozwiązanie wzorcowe — zbiory.


def first_repeated(items):
    """Zwraca pierwszy element, który pojawia się po raz drugi, albo None."""
    # Napis też da się przejść pętlą, ale zadanie wymaga listy.
    if not isinstance(items, list):
        raise TypeError(f"items musi być listą, a jest typu {type(items).__name__}")
    seen = set()
    for item in items:
        if item in seen:  # `in` na zbiorze jest natychmiastowe; lista w liście -> TypeError
            return item
        seen.add(item)
    return None


def mutual_friends(network, a, b):
    """Zwraca posortowaną listę wspólnych znajomych osób a i b."""
    if not isinstance(network, dict):
        raise TypeError(f"network musi być słownikiem, a jest typu {type(network).__name__}")
    common = set(network[a]) & set(network[b])  # brak osoby w sieci -> KeyError
    return sorted(common)  # zbiór nie ma kolejności, więc wynik sortujemy


def suggest_friends(network, person):
    """Zwraca posortowaną listę znajomych znajomych, których person jeszcze nie zna."""
    if not isinstance(network, dict):
        raise TypeError(f"network musi być słownikiem, a jest typu {type(network).__name__}")
    friends = set(network[person])  # brak osoby w sieci -> KeyError
    candidates = set()
    for friend in friends:
        # Znajomy bez własnego wpisu w sieci to ktoś bez (znanych nam) znajomych.
        candidates |= set(network.get(friend, []))
    candidates -= friends  # bez obecnych znajomych...
    candidates.discard(person)  # ...i bez samej osoby (jest znajomą swoich znajomych)
    return sorted(candidates)
