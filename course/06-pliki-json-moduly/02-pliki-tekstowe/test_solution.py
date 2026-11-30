import pytest

from solution import add_note, load_notes, save_notes, search_notes


def read(path):
    return path.read_text(encoding="utf-8")


@pytest.fixture
def notes_file(tmp_path):
    return tmp_path / "notatki.txt"


# --- save_notes -------------------------------------------------------------


@pytest.mark.parametrize(
    ("notes", "expected_content"),
    [
        (["kupić mleko", "zadzwonić do mamy"], "kupić mleko\nzadzwonić do mamy\n"),
        (["Zażółć gęślą jaźń"], "Zażółć gęślą jaźń\n"),  # polskie znaki
        ([], ""),  # pusta lista -> pusty plik
    ],
    ids=["two-notes", "polish-letters", "empty-list"],
)
def test_save_notes_writes_one_note_per_line(notes_file, notes, expected_content):
    count = save_notes(notes_file, notes)
    expected = len(notes)
    assert count == expected, f"save_notes('notatki.txt', {notes!r}) powinno zwrócić {expected!r}, a zwróciło {count!r}"
    result = read(notes_file)
    assert result == expected_content, (
        f"read_text() po save_notes('notatki.txt', {notes!r}) powinno zwrócić {expected_content!r}, a zwróciło {result!r}"
    )


def test_save_notes_overwrites_file(notes_file):
    notes_file.write_text("stara notatka\n", encoding="utf-8")
    save_notes(notes_file, ["nowa notatka"])
    expected = "nowa notatka\n"
    result = read(notes_file)
    assert result == expected, (
        f"read_text() po save_notes('notatki.txt', ['nowa notatka']) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    "notes",
    [["dwie\nlinie"], [""], ["   "], ["dobra", "zła\n"]],
    ids=["newline", "empty", "spaces", "second-invalid"],
)
def test_save_notes_rejects_invalid_notes(notes_file, notes):
    with pytest.raises(ValueError):
        save_notes(notes_file, notes)


def test_save_notes_keeps_file_when_note_is_invalid(notes_file):
    notes_file.write_text("ważna notatka\n", encoding="utf-8")
    with pytest.raises(ValueError):
        save_notes(notes_file, ["dobra", "zła\nnotatka"])
    expected = "ważna notatka\n"
    result = read(notes_file)
    assert result == expected, (
        f"read_text() po nieudanym save_notes powinno zwrócić {expected!r} (plik bez zmian), a zwróciło {result!r}"
    )


@pytest.mark.parametrize("notes", ["kupić mleko", None, ("krotka",), [1, 2], ["dobra", None]])
def test_save_notes_rejects_wrong_types(notes_file, notes):
    with pytest.raises(TypeError):
        save_notes(notes_file, notes)


# --- load_notes -------------------------------------------------------------


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        ("kupić mleko\nzadzwonić do mamy\n", ["kupić mleko", "zadzwonić do mamy"]),
        ("kupić mleko\n\n   \nkupić chleb\n", ["kupić mleko", "kupić chleb"]),  # puste linie pomijamy
        ("  wcięta notatka  \n\tz tabulatorem\n", ["wcięta notatka", "z tabulatorem"]),
        ("bez końca linii", ["bez końca linii"]),  # ostatnia linia bez "\n"
        ("", []),  # pusty plik
    ],
    ids=["two-lines", "blank-lines", "whitespace", "no-final-newline", "empty-file"],
)
def test_load_notes(notes_file, content, expected):
    notes_file.write_text(content, encoding="utf-8")
    result = load_notes(notes_file)
    assert result == expected, f"load_notes('notatki.txt') dla treści {content!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_load_notes_windows_line_endings(notes_file):
    notes_file.write_bytes("pierwsza\r\ndruga\r\n".encode("utf-8"))  # plik zapisany na Windowsie
    expected = ["pierwsza", "druga"]
    result = load_notes(notes_file)
    assert result == expected, f"load_notes('notatki.txt') powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_load_notes_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_notes(tmp_path / "nie-ma-mnie.txt")


def test_save_then_load_round_trip(notes_file):
    notes = ["kupić mleko", "oddać książkę", "Zażółć gęślą jaźń"]
    save_notes(notes_file, notes)
    result = load_notes(notes_file)
    assert result == notes, f"load_notes() po save_notes(..., {notes!r}) powinno zwrócić {notes!r}, a zwróciło {result!r}"


# --- add_note ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("initial", "note", "expected"),
    [
        (None, "kupić mleko", "kupić mleko\n"),  # brak pliku -> add_note go tworzy
        ("", "kupić mleko", "kupić mleko\n"),  # pusty plik
        ("pierwsza\n", "druga", "pierwsza\ndruga\n"),
        ("pierwsza", "druga", "pierwsza\ndruga\n"),  # plik bez "\n" na końcu
        ("a\n\n", "b", "a\n\nb\n"),
    ],
    ids=["missing-file", "empty-file", "with-final-newline", "without-final-newline", "blank-line-at-end"],
)
def test_add_note(notes_file, initial, note, expected):
    if initial is not None:
        notes_file.write_text(initial, encoding="utf-8")
    add_note(notes_file, note)
    created = notes_file.exists()
    assert created == True, f"exists() po add_note('notatki.txt', {note!r}) powinno zwrócić True, a zwróciło {created!r}"
    result = read(notes_file)
    assert result == expected, (
        f"read_text() po add_note('notatki.txt', {note!r}) dla treści {initial!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_add_note_twice(notes_file):
    add_note(notes_file, "pierwsza")
    add_note(notes_file, "druga")
    created = notes_file.exists()
    assert created == True, f"exists() po add_note('notatki.txt', 'pierwsza') powinno zwrócić True, a zwróciło {created!r}"
    expected = "pierwsza\ndruga\n"
    result = read(notes_file)
    assert result == expected, f"read_text() po dwóch wywołaniach add_note powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("note", ["", "   ", "dwie\nlinie"], ids=["empty", "spaces", "newline"])
def test_add_note_rejects_invalid_note(notes_file, note):
    with pytest.raises(ValueError):
        add_note(notes_file, note)
    # Odrzucona notatka nie może utworzyć pliku — sprawdzenie musi być przed open().
    expected = False
    result = notes_file.exists()
    assert result == expected, (
        f"exists() po odrzuconym add_note('notatki.txt', {note!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("note", [None, 42, ["lista"]])
def test_add_note_rejects_non_text(notes_file, note):
    with pytest.raises(TypeError):
        add_note(notes_file, note)


# --- search_notes -----------------------------------------------------------

SEARCH_CONTENT = "Kupić mleko\n\nzadzwonić do mamy\nmleko owsiane?\nKUPIĆ CHLEB\n"


@pytest.mark.parametrize(
    ("phrase", "expected"),
    [
        ("mleko", [(1, "Kupić mleko"), (4, "mleko owsiane?")]),
        ("kupić", [(1, "Kupić mleko"), (5, "KUPIĆ CHLEB")]),  # bez względu na wielkość liter
        ("MAM", [(3, "zadzwonić do mamy")]),  # numer linii liczy też pustą linię 2
        ("?", [(4, "mleko owsiane?")]),
        ("pomidory", []),
    ],
)
def test_search_notes(notes_file, phrase, expected):
    notes_file.write_text(SEARCH_CONTENT, encoding="utf-8")
    result = search_notes(notes_file, phrase)
    assert result == expected, f"search_notes('notatki.txt', {phrase!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_search_notes_empty_file(notes_file):
    notes_file.write_text("", encoding="utf-8")
    expected = []
    result = search_notes(notes_file, "mleko")
    assert result == expected, f"search_notes('notatki.txt', 'mleko') powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("phrase", ["", "   "])
def test_search_notes_rejects_empty_phrase(notes_file, phrase):
    notes_file.write_text(SEARCH_CONTENT, encoding="utf-8")
    with pytest.raises(ValueError):
        search_notes(notes_file, phrase)


@pytest.mark.parametrize("phrase", [None, 5])
def test_search_notes_rejects_non_text_phrase(notes_file, phrase):
    notes_file.write_text(SEARCH_CONTENT, encoding="utf-8")
    with pytest.raises(TypeError):
        search_notes(notes_file, phrase)


def test_search_notes_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        search_notes(tmp_path / "nie-ma-mnie.txt", "mleko")


# --- wspólne: ścieżka musi być obiektem Path ---------------------------------

FUNCTIONS = [
    pytest.param(lambda path: save_notes(path, ["notatka"]), id="save_notes"),
    pytest.param(load_notes, id="load_notes"),
    pytest.param(lambda path: add_note(path, "notatka"), id="add_note"),
    pytest.param(lambda path: search_notes(path, "notatka"), id="search_notes"),
]


@pytest.mark.parametrize("function", FUNCTIONS)
@pytest.mark.parametrize("path", ["notatki.txt", None])
def test_functions_reject_non_path(tmp_path, monkeypatch, function, path):
    monkeypatch.chdir(tmp_path)  # gdyby funkcja jednak coś zapisała, trafi to do katalogu tymczasowego
    with pytest.raises(TypeError):
        function(path)
