import pytest

from solution import LRUCache

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.

EXAMPLE = 'LRUCache(2), put("a", 1), put("b", 2)'


@pytest.mark.public
def test_example_get():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    result = cache.get("a")
    assert result == 1, f'get("a") po {EXAMPLE} powinno zwrócić {1!r}, a zwróciło {result!r}'
    cache.put("c", 3)
    result = cache.get("b")
    assert result is None, f'get("b") po {EXAMPLE}, get("a"), put("c", 3) powinno zwrócić {None!r}, a zwróciło {result!r}'


@pytest.mark.public
def test_example_keys_and_len():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")
    cache.put("c", 3)
    history = f'{EXAMPLE}, get("a"), put("c", 3)'
    expected = ["a", "c"]
    result = cache.keys()
    assert result == expected, f"keys() po {history} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = len(cache)
    assert result == 2, f"len(cache) po {history} powinno zwrócić {2!r}, a zwróciło {result!r}"


def test_put_overwrites_and_refreshes_key():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)  # nadpisanie: bez usuwania, "a" staje się najświeższe
    history = 'LRUCache(2), put("a", 1), put("b", 2), put("a", 10)'
    result = len(cache)
    assert result == 2, f"len(cache) po {history} powinno zwrócić {2!r}, a zwróciło {result!r}"
    expected = ["b", "a"]
    result = cache.keys()
    assert result == expected, f"keys() po {history} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    cache.put("c", 3)  # wypada "b", bo "a" zostało odświeżone
    expected = ["a", "c"]
    result = cache.keys()
    assert result == expected, f'keys() po {history}, put("c", 3) powinno zwrócić {expected!r}, a zwróciło {result!r}'
    result = cache.get("a")
    assert result == 10, f'get("a") po {history}, put("c", 3) powinno zwrócić {10!r}, a zwróciło {result!r}'


def test_get_missing_key_returns_default_and_changes_nothing():
    cache = LRUCache(2)
    result = cache.get("x")
    assert result is None, f'get("x") na pustym cache powinno zwrócić {None!r}, a zwróciło {result!r}'
    result = cache.get("x", 0)
    assert result == 0, f'get("x", 0) na pustym cache powinno zwrócić {0!r}, a zwróciło {result!r}'
    result = "x" in cache
    assert result is False, f'"x" in cache po get("x") powinno zwrócić {False!r}, a zwróciło {result!r}'
    result = len(cache)
    assert result == 0, f'len(cache) po get("x") powinno zwrócić {0!r}, a zwróciło {result!r}'


def test_get_missing_key_does_not_refresh_anything():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("zz")
    cache.put("c", 3)
    expected = ["b", "c"]
    result = cache.keys()
    assert result == expected, (
        f'keys() po LRUCache(2), put("a", 1), put("b", 2), get("zz"), put("c", 3) '
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_contains_does_not_refresh_key():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    result = "a" in cache
    assert result is True, f'"a" in cache po {EXAMPLE} powinno zwrócić {True!r}, a zwróciło {result!r}'
    cache.put("c", 3)  # wypada "a" — samo sprawdzenie `in` go nie odświeżyło
    history = f'{EXAMPLE}, "a" in cache, put("c", 3)'
    expected = ["b", "c"]
    result = cache.keys()
    assert result == expected, f"keys() po {history} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = "a" in cache
    assert result is False, f'"a" in cache po {history} powinno zwrócić {False!r}, a zwróciło {result!r}'


def test_get_refreshes_key():
    cache = LRUCache(3)
    for key, value in [("a", 1), ("b", 2), ("c", 3)]:
        cache.put(key, value)
    cache.get("a")
    cache.get("b")
    history = 'LRUCache(3), put("a", 1), put("b", 2), put("c", 3), get("a"), get("b")'
    expected = ["c", "a", "b"]
    result = cache.keys()
    assert result == expected, f"keys() po {history} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    cache.put("d", 4)
    expected = ["a", "b", "d"]
    result = cache.keys()
    assert result == expected, f'keys() po {history}, put("d", 4) powinno zwrócić {expected!r}, a zwróciło {result!r}'


def test_none_is_a_stored_value():
    cache = LRUCache(2)
    cache.put("a", None)
    result = cache.get("a", "brak")
    assert result is None, f'get("a", "brak") po put("a", None) powinno zwrócić {None!r}, a zwróciło {result!r}'
    result = "a" in cache
    assert result is True, f'"a" in cache po put("a", None) powinno zwrócić {True!r}, a zwróciło {result!r}'


def test_capacity_one():
    cache = LRUCache(1)
    cache.put("a", 1)
    cache.put("b", 2)
    history = 'LRUCache(1), put("a", 1), put("b", 2)'
    expected = ["b"]
    result = cache.keys()
    assert result == expected, f"keys() po {history} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = cache.get("a")
    assert result is None, f'get("a") po {history} powinno zwrócić {None!r}, a zwróciło {result!r}'
    result = cache.get("b")
    assert result == 2, f'get("b") po {history} powinno zwrócić {2!r}, a zwróciło {result!r}'


def test_same_key_many_times_takes_one_place():
    cache = LRUCache(3)
    for value in (1, 2, 3):
        cache.put("a", value)
    history = 'LRUCache(3), put("a", 1), put("a", 2), put("a", 3)'
    result = len(cache)
    assert result == 1, f"len(cache) po {history} powinno zwrócić {1!r}, a zwróciło {result!r}"
    result = cache.get("a")
    assert result == 3, f'get("a") po {history} powinno zwrócić {3!r}, a zwróciło {result!r}'


def test_many_puts_keep_only_most_recent():
    cache = LRUCache(100)
    for number in range(1000):
        cache.put(number, number * number)
    history = "LRUCache(100) i put(i, i * i) dla i od 0 do 999"
    result = len(cache)
    assert result == 100, f"len(cache) po {history} powinno zwrócić {100!r}, a zwróciło {result!r}"
    expected = list(range(900, 1000))
    result = cache.keys()
    assert result == expected, f"keys() po {history} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = cache.get(950)
    assert result == 902500, f"get(950) po {history} powinno zwrócić {902500!r}, a zwróciło {result!r}"
    result = cache.get(899)
    assert result is None, f"get(899) po {history} powinno zwrócić {None!r}, a zwróciło {result!r}"


def test_keys_returns_a_new_list():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.keys().append("zz")
    expected = ["a", "b"]
    result = cache.keys()
    assert result == expected, (
        f'keys() po {EXAMPLE} i dopisaniu "zz" do poprzedniego wyniku keys() '
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_caches_are_independent():
    first, second = LRUCache(2), LRUCache(2)
    first.put("a", 1)
    result = "a" in second
    assert result is False, f'"a" in second po first.put("a", 1) powinno zwrócić {False!r}, a zwróciło {result!r}'
    result = second.keys()
    assert result == [], f'second.keys() po first.put("a", 1) powinno zwrócić {[]!r}, a zwróciło {result!r}'


@pytest.mark.parametrize("capacity", [0, -3])
def test_rejects_capacity_below_one(capacity):
    with pytest.raises(ValueError):
        LRUCache(capacity)


@pytest.mark.parametrize("capacity", ["2", None, 2.5])
def test_rejects_non_integer_capacity(capacity):
    with pytest.raises(TypeError):
        LRUCache(capacity)
