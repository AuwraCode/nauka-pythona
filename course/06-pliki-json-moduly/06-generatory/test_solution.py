import inspect

import pytest

from solution import batched, filter_level, read_lines

LOG = [
    "2026-11-29 10:00:01 INFO Serwer wystartował",
    "2026-11-29 10:00:02 ERROR Brak połączenia z bazą",
    "2026-11-29 10:00:03 WARNING Wolna odpowiedź: 2.5 s",
    "2026-11-29 10:00:04 INFO Wykryto słowo ERROR w treści",  # ERROR w treści, ale poziom to INFO
    "zepsuta linia",  # za mało pól
    "2026-11-29 10:00:05 ERROR Brak miejsca na dysku",
]


class Source:
    """Iterator, który liczy, ile elementów z niego pobrano (atrybut taken)."""

    def __init__(self, items):
        self._items = iter(items)
        self.taken = 0

    def __iter__(self):
        return self

    def __next__(self):
        item = next(self._items)
        self.taken += 1
        return item


def collect(result):
    """Zamienia wynik generatora na listę; None (funkcja bez return) zostaje None."""
    return None if result is None else list(result)


def require_generator(result, call):
    is_generator = inspect.isgenerator(result)
    assert is_generator == True, f"inspect.isgenerator({call}) powinno zwrócić True, a zwróciło {is_generator!r} — użyj yield"
    return result


def log_line(number):
    level = "ERROR" if number % 1000 == 999 else "INFO"
    return f"2026-11-29 10:{number // 60 % 60:02d}:{number % 60:02d} {level} Zdarzenie numer {number}"


def make_big_log(path):
    """Około 2 MB poprawnego logu (co tysięczna linia to ERROR), a na samym końcu uszkodzone bajty.

    Funkcja czytająca leniwie nigdy nie dotrze do końca, jeśli pobierzesz tylko pierwsze linie.
    Funkcja, która wczytuje cały plik naraz, wywróci się na UnicodeDecodeError.
    """
    text = "".join(log_line(number) + "\n" for number in range(40_000))
    path.write_bytes(text.encode("utf-8") + b"\xff\xfe uszkodzony koniec pliku\n")
    return path


EAGER_MESSAGE = (
    "read_lines wczytało cały plik naraz i trafiło na uszkodzony koniec pliku — "
    "czytaj plik linia po linii (for line in file) i oddawaj linie przez yield"
)
PIPELINE_EAGER_MESSAGE = (
    "potok dotarł do uszkodzonego końca pliku, choć potrzebne są tylko pierwsze linie — któraś z funkcji "
    "pobiera wszystko naraz (każda ma oddawać elementy przez yield i pobierać tylko tyle, ile potrzebuje)"
)


# --- read_lines -------------------------------------------------------------


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        (
            "2026-11-29 10:00:01 INFO Start\n\n2026-11-29 10:00:02 ERROR Brak połączenia   \n   \n2026-11-29 10:00:03 INFO Koniec",
            ["2026-11-29 10:00:01 INFO Start", "2026-11-29 10:00:02 ERROR Brak połączenia", "2026-11-29 10:00:03 INFO Koniec"],
        ),
        ("  wcięcie zostaje\t\n", ["  wcięcie zostaje"]),  # usuwamy tylko białe znaki na końcu
        ("\n\n   \n", []),  # same puste linie
        ("", []),  # pusty plik
    ],
    ids=["log", "indent", "blank-lines", "empty-file"],
)
def test_read_lines(tmp_path, content, expected):
    path = tmp_path / "app.log"
    path.write_text(content, encoding="utf-8")
    result = collect(read_lines(path))
    assert result == expected, f"list(read_lines('app.log')) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_read_lines_windows_line_endings(tmp_path):
    path = tmp_path / "app.log"
    path.write_bytes(b"pierwsza\r\ndruga\r\n")
    expected = ["pierwsza", "druga"]
    result = collect(read_lines(path))
    assert result == expected, f"list(read_lines('app.log')) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_read_lines_is_lazy(tmp_path):
    path = make_big_log(tmp_path / "duzy.log")
    try:
        lines = require_generator(read_lines(path), "read_lines('duzy.log')")
        result = [next(lines), next(lines)]
    except UnicodeDecodeError:
        pytest.fail(EAGER_MESSAGE)
    expected = [log_line(0), log_line(1)]
    assert result == expected, f"dwa razy next(read_lines('duzy.log')) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_read_lines_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        collect(read_lines(tmp_path / "nie-ma-mnie.log"))


@pytest.mark.parametrize("path", ["app.log", None])
def test_read_lines_rejects_non_path(path):
    with pytest.raises(TypeError):
        collect(read_lines(path))


# --- filter_level -----------------------------------------------------------


@pytest.mark.parametrize(
    ("level", "expected"),
    [
        ("ERROR", [LOG[1], LOG[5]]),
        ("INFO", [LOG[0], LOG[3]]),
        ("WARNING", [LOG[2]]),
        ("CRITICAL", []),
    ],
)
def test_filter_level(level, expected):
    result = collect(filter_level(LOG, level))
    assert result == expected, f"list(filter_level(LOG, {level!r})) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_filter_level_accepts_any_iterable():
    lines = (line for line in LOG)  # generator zamiast listy
    expected = [LOG[2]]
    result = collect(filter_level(lines, "WARNING"))
    assert result == expected, f"list(filter_level(<generator>, 'WARNING')) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_filter_level_empty_input():
    expected = []
    result = collect(filter_level([], "ERROR"))
    assert result == expected, f"list(filter_level([], 'ERROR')) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_filter_level_is_lazy():
    source = Source(LOG)
    lines = require_generator(filter_level(source, "ERROR"), "filter_level(source, 'ERROR')")
    result = source.taken
    assert result == 0, f"source.taken przed pierwszym next() powinno zwrócić 0, a zwróciło {result!r}"
    first = next(lines)
    assert first == LOG[1], f"next(filter_level(source, 'ERROR')) powinno zwrócić {LOG[1]!r}, a zwróciło {first!r}"
    result = source.taken
    assert result == 2, f"source.taken po pierwszym next(filter_level(source, 'ERROR')) powinno zwrócić 2, a zwróciło {result!r}"


@pytest.mark.parametrize("level", ["error", "BŁĄD", "", "ERROR "])
def test_filter_level_rejects_unknown_level(level):
    with pytest.raises(ValueError):
        collect(filter_level(LOG, level))


@pytest.mark.parametrize("level", [None, 40])
def test_filter_level_rejects_non_text_level(level):
    with pytest.raises(TypeError):
        collect(filter_level(LOG, level))


# --- batched ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("items", "size", "expected"),
    [
        (range(7), 3, [[0, 1, 2], [3, 4, 5], [6]]),  # ostatnia paczka niepełna
        (range(6), 3, [[0, 1, 2], [3, 4, 5]]),
        ("abcde", 2, [["a", "b"], ["c", "d"], ["e"]]),
        (range(3), 5, [[0, 1, 2]]),  # mniej elementów niż size
        (range(3), 1, [[0], [1], [2]]),
        ([], 3, []),
    ],
    ids=["partial-last", "exact", "string", "short", "size-one", "empty"],
)
def test_batched(items, size, expected):
    result = collect(batched(items, size))
    assert result == expected, f"list(batched({items!r}, {size!r})) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_batched_takes_only_what_it_needs():
    source = Source(range(100))
    batches = require_generator(batched(source, 3), "batched(source, 3)")
    first = next(batches)
    assert first == [0, 1, 2], f"next(batched(source, 3)) powinno zwrócić [0, 1, 2], a zwróciło {first!r}"
    result = source.taken
    assert result == 3, f"source.taken po pierwszym next(batched(source, 3)) powinno zwrócić 3, a zwróciło {result!r}"


@pytest.mark.parametrize("size", [0, -2])
def test_batched_rejects_too_small_size(size):
    with pytest.raises(ValueError):
        collect(batched([1, 2, 3], size))


@pytest.mark.parametrize("size", [2.0, "3", None])
def test_batched_rejects_non_int_size(size):
    with pytest.raises(TypeError):
        collect(batched([1, 2, 3], size))


def test_batched_rejects_none_items():
    with pytest.raises(TypeError):
        collect(batched(None, 2))


# --- wszystko razem ---------------------------------------------------------


def test_pipeline_on_big_file(tmp_path):
    path = make_big_log(tmp_path / "duzy.log")
    try:
        pipeline = require_generator(
            batched(filter_level(read_lines(path), "ERROR"), 2),
            "batched(filter_level(read_lines('duzy.log'), 'ERROR'), 2)",
        )
        result = next(pipeline)
    except UnicodeDecodeError:
        pytest.fail(PIPELINE_EAGER_MESSAGE)
    expected = [log_line(999), log_line(1999)]
    assert result == expected, (
        f"next(batched(filter_level(read_lines('duzy.log'), 'ERROR'), 2)) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )
