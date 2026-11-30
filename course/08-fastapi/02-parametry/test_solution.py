import pytest
from fastapi.testclient import TestClient

from solution import Genre, create_app


def query(params):
    """Parametry jako czytelny napis, np. genre=sci-fi&limit=2 (bez kodowania polskich znaków)."""
    return "&".join(f"{key}={value}" for key, value in params.items())


def describe(path, params):
    """Zapis żądania do komunikatów, np. GET /books?genre=sci-fi&limit=2."""
    return f"GET {path}?{query(params)}" if params else f"GET {path}"


def ids_of(body):
    """Z listy książek zostawia same id — tak łatwiej porównać wynik. Inne odpowiedzi zwraca bez zmian."""
    if isinstance(body, list) and all(isinstance(book, dict) and "id" in book for book in body):
        return [book["id"] for book in body]
    return body


def get_ids(path, params=None):
    client = TestClient(create_app())
    response = client.get(path, params=params)
    return response.status_code, ids_of(response.json())


def get_status(path, params=None):
    client = TestClient(create_app())
    return client.get(path, params=params).status_code


def test_book_has_all_fields():
    client = TestClient(create_app())
    response = client.get("/books", params={"limit": 1})
    result = (response.status_code, response.json())
    expected = (200, [{"id": 1, "title": "Hobbit", "author": "J.R.R. Tolkien", "year": 1937, "genre": "fantasy"}])
    assert result == expected, f"GET /books?limit=1 powinno zwrócić {expected!r}, a zwróciło {result!r}"


BOOKS_CASES = [
    ({}, [1, 2, 3, 4, 5]),  # domyślny limit to 5
    ({"limit": 20}, [1, 2, 3, 4, 5, 6, 7]),
    ({"limit": 1}, [1]),
    ({"genre": "sci-fi"}, [3, 4, 7]),
    ({"genre": "romans"}, []),  # gatunek dozwolony, ale bez książek
    ({"year_from": 1960}, [2, 3, 4, 7]),
    ({"year_from": 1965, "limit": 20}, [2, 4, 7]),  # rok graniczny się liczy
    ({"year_from": 2000}, []),
    ({"sort": "title"}, [7, 4, 1, 6, 5]),
    ({"sort": "year"}, [6, 5, 1, 3, 4]),  # limit dopiero po sortowaniu
    ({"sort": "year", "limit": 20}, [6, 5, 1, 3, 4, 7, 2]),  # remis 1965: najpierw id 4
    ({"genre": "fantasy", "limit": 1}, [1]),
    ({"genre": "sci-fi", "year_from": 1962, "sort": "title"}, [7, 4]),
    ({"genre": "klasyka", "year_from": 1900}, []),
]


@pytest.mark.parametrize(
    ("params", "expected_ids"), BOOKS_CASES, ids=[query(params) or "defaults" for params, _ in BOOKS_CASES]
)
def test_list_books(params, expected_ids):
    result = get_ids("/books", params)
    expected = (200, expected_ids)
    call = describe("/books", params)
    assert result == expected, f"{call} → id książek powinno zwrócić {expected!r}, a zwróciło {result!r}"


INVALID_BOOKS_PARAMS = [
    {"limit": 0},
    {"limit": 21},
    {"limit": "dużo"},
    {"genre": "horror"},
    {"genre": "Fantasy"},  # wielkość liter ma znaczenie
    {"sort": "author"},
    {"year_from": "dawno"},
]


@pytest.mark.parametrize("params", INVALID_BOOKS_PARAMS, ids=[query(params) for params in INVALID_BOOKS_PARAMS])
def test_list_books_rejects_invalid_params(params):
    result = get_status("/books", params)
    assert result == 422, f"{describe('/books', params)} powinno zwrócić 422, a zwróciło {result!r}"


DECADE_CASES = [
    (1960, [3, 4, 7]),
    (1930, [1, 5]),
    (1990, [2]),
    (1890, [6]),
    (2000, []),  # dekada bez książek
]


@pytest.mark.parametrize(("decade", "expected_ids"), DECADE_CASES, ids=[str(decade) for decade, _ in DECADE_CASES])
def test_books_from_decade(decade, expected_ids):
    result = get_ids(f"/books/decade/{decade}")
    expected = (200, expected_ids)
    call = f"GET /books/decade/{decade}"
    assert result == expected, f"{call} → id książek powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("decade", ["1965", "1961", "lata60", "19.5"])
def test_decade_must_be_multiple_of_ten(decade):
    result = get_status(f"/books/decade/{decade}")
    assert result == 422, f"GET /books/decade/{decade} powinno zwrócić 422, a zwróciło {result!r}"


SEARCH_CASES = [
    ("lem", [3, 7]),  # autor
    ("LEM", [3, 7]),  # bez względu na wielkość liter
    ("hobbit", [1]),  # tytuł
    ("WIEDŹMIN", [2]),
    ("ie", [1, 2, 5]),  # w tytule albo w autorze, kolejność według id
    ("xyz", []),
]


@pytest.mark.parametrize(("q", "expected_ids"), SEARCH_CASES, ids=[q for q, _ in SEARCH_CASES])
def test_search(q, expected_ids):
    result = get_ids("/search", {"q": q})
    expected = (200, expected_ids)
    call = describe("/search", {"q": q})
    assert result == expected, f"{call} → id książek powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("params", [{}, {"q": "a"}, {"q": ""}], ids=["no-q", "q=a", "empty-q"])
def test_search_requires_two_characters(params):
    result = get_status("/search", params)
    assert result == 422, f"{describe('/search', params)} powinno zwrócić 422, a zwróciło {result!r}"


def test_genre_values():
    result = [genre.value for genre in Genre]
    expected = ["fantasy", "sci-fi", "kryminal", "klasyka", "romans"]
    assert result == expected, f"[genre.value for genre in Genre] powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("value", ["fantasy", "sci-fi", "romans"])
def test_genre_is_a_string(value):
    result = Genre(value)
    assert result == value, f"Genre({value!r}) powinno zwrócić {value!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("value", ["horror", "Fantasy", "sci_fi", ""])
def test_genre_rejects_unknown_values(value):
    with pytest.raises(ValueError):
        Genre(value)
