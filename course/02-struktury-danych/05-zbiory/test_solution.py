import copy

import pytest

from solution import first_repeated, mutual_friends, suggest_friends

# Sieć z treści zadania — w komunikatach testów występuje jako `network`.
NETWORK = {
    "Ala": ["Bartek", "Celina"],
    "Bartek": ["Ala", "Celina", "Darek"],
    "Celina": ["Ala", "Bartek"],
    "Darek": ["Bartek"],
    "Ewa": [],
}


def network():
    return copy.deepcopy(NETWORK)  # świeża kopia dla każdego testu


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([3, 1, 4, 1, 3], 1),  # drugie 1 pojawia się wcześniej niż drugie 3
        (["b", "a", "c", "a", "b"], "a"),
        ([5, 1, 2, 3, 5], 5),  # powtórzenie dopiero na końcu
        ([7, 7], 7),  # powtórzenie tuż obok
        ([(0, 0), (1, 1), (0, 0)], (0, 0)),  # krotki też mogą być w zbiorze
        (["Ala", "ala"], None),  # wielkość liter ma znaczenie
        ([1, 2, 3], None),  # brak powtórzeń
        ([], None),  # pusta lista
    ],
)
def test_first_repeated(items, expected):
    call = f"first_repeated({items!r})"
    result = first_repeated(items)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "items",
    [
        None,
        "abca",  # napis to nie lista
        [[1], [1]],  # listy nie mogą być elementami zbioru — TypeError zgłosi Python
    ],
)
def test_first_repeated_rejects_wrong_types(items):
    with pytest.raises(TypeError):
        first_repeated(items)


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ("Ala", "Darek", ["Bartek"]),
        ("Ala", "Bartek", ["Celina"]),
        ("Bartek", "Celina", ["Ala"]),
        ("Celina", "Darek", ["Bartek"]),
        ("Darek", "Ewa", []),  # Ewa nie ma znajomych
    ],
)
def test_mutual_friends(a, b, expected):
    call = f"mutual_friends(network, {a!r}, {b!r})"
    result = mutual_friends(network(), a, b)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("net", "expected"),
    [
        # powtórzenia na listach znajomych nie mogą się powtórzyć w wyniku
        ({"Xawery": ["Ola", "Adam", "Ola", "Zyta"], "Yga": ["Zyta", "Adam", "Adam", "Ola"]}, ["Adam", "Ola", "Zyta"]),
        # zbiór nie ma kolejności — wynik trzeba posortować
        (
            {"Xawery": ["Ola", "Kuba", "Zyta", "Bartek", "Iza", "Adam"], "Yga": ["Kuba", "Zyta", "Iza", "Adam", "Ola", "Bartek"]},
            ["Adam", "Bartek", "Iza", "Kuba", "Ola", "Zyta"],
        ),
    ],
)
def test_mutual_friends_sorted_without_duplicates(net, expected):
    call = f"mutual_friends({net!r}, 'Xawery', 'Yga')"
    result = mutual_friends(net, "Xawery", "Yga")
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_mutual_friends_leaves_network_unchanged():
    net = network()
    mutual_friends(net, "Ala", "Darek")
    assert net == NETWORK, f"mutual_friends nie może zmieniać sieci, a zmieniło ją na {net!r}"


@pytest.mark.parametrize(("a", "b"), [("Ala", "Zenon"), ("Zenon", "Ala")])
def test_mutual_friends_rejects_unknown_person(a, b):
    with pytest.raises(KeyError):
        mutual_friends(network(), a, b)


@pytest.mark.parametrize("net", [None, [("Ala", ["Bartek"])]])
def test_mutual_friends_rejects_non_dict(net):
    with pytest.raises(TypeError):
        mutual_friends(net, "Ala", "Bartek")


@pytest.mark.parametrize(
    ("person", "expected"),
    [
        ("Ala", ["Darek"]),
        ("Darek", ["Ala", "Celina"]),
        ("Celina", ["Darek"]),
        ("Bartek", []),  # zna już wszystkich znajomych swoich znajomych
        ("Ewa", []),  # brak znajomych — brak propozycji
    ],
)
def test_suggest_friends(person, expected):
    call = f"suggest_friends(network, {person!r})"
    result = suggest_friends(network(), person)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_suggest_friends_friend_without_entry():
    # "Gosia" jest znajomą Ali, ale nie ma własnego wpisu w sieci — traktujemy ją jak osobę bez znajomych.
    net = {"Ala": ["Bartek", "Gosia"], "Bartek": ["Ala", "Celina"], "Celina": ["Bartek"]}
    expected = ["Celina"]
    result = suggest_friends(net, "Ala")
    assert result == expected, f"suggest_friends({net!r}, 'Ala') powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("net", "expected"),
    [
        # D jest znajomym zarówno B, jak i C — w wyniku ma się pojawić raz
        ({"A": ["B", "C"], "B": ["A", "D", "D"], "C": ["A", "D"], "D": ["B", "C"]}, ["D"]),
        # wiele propozycji — posortowanych alfabetycznie
        (
            {"A": ["B"], "B": ["A", "Zyta", "Ola", "Kuba", "Edek", "Iza"]},
            ["Edek", "Iza", "Kuba", "Ola", "Zyta"],
        ),
    ],
)
def test_suggest_friends_sorted_without_duplicates(net, expected):
    call = f"suggest_friends({net!r}, 'A')"
    result = suggest_friends(net, "A")
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_suggest_friends_leaves_network_unchanged():
    net = network()
    suggest_friends(net, "Darek")
    assert net == NETWORK, f"suggest_friends nie może zmieniać sieci, a zmieniło ją na {net!r}"


def test_suggest_friends_rejects_unknown_person():
    with pytest.raises(KeyError):
        suggest_friends(network(), "Zenon")


@pytest.mark.parametrize("net", [None, ["Ala", "Bartek"]])
def test_suggest_friends_rejects_non_dict(net):
    with pytest.raises(TypeError):
        suggest_friends(net, "Ala")
