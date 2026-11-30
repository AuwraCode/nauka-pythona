from pathlib import Path

import pytest

from solution import count_by_suffix, find_files, list_files

# Drzewo plików budowane w katalogu tymczasowym każdego testu (tmp_path):
#
# projekt/
# ├── .gitignore
# ├── Makefile
# ├── ZDJECIE.JPG
# ├── archiwum.tar.gz
# ├── notatki.txt
# ├── plan.txt
# ├── raport.pdf
# ├── kopia.txt/          <- folder, choć nazwą udaje plik
# │   └── notatki.txt
# ├── pusty/              <- pusty folder
# └── zdjecia/
#     ├── las.jpg
#     ├── morze.jpg
#     ├── opis.txt
#     └── stare/
#         └── szkic.txt
FILES = [
    (".gitignore",),
    ("Makefile",),
    ("ZDJECIE.JPG",),
    ("archiwum.tar.gz",),
    ("notatki.txt",),
    ("plan.txt",),
    ("raport.pdf",),
    ("kopia.txt", "notatki.txt"),
    ("zdjecia", "las.jpg"),
    ("zdjecia", "morze.jpg"),
    ("zdjecia", "opis.txt"),
    ("zdjecia", "stare", "szkic.txt"),
]


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "projekt"
    for parts in FILES:
        path = root.joinpath(*parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"dane")
    (root / "pusty").mkdir()
    return root


def test_list_files_returns_sorted_names(project):
    expected = [".gitignore", "Makefile", "ZDJECIE.JPG", "archiwum.tar.gz", "notatki.txt", "plan.txt", "raport.pdf"]
    result = list_files(project)
    assert result == expected, f"list_files('projekt') powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("suffix", "expected"),
    [
        (".txt", ["notatki.txt", "plan.txt"]),  # bez folderu kopia.txt i bez plików z podfolderów
        (".jpg", ["ZDJECIE.JPG"]),  # wielkość liter rozszerzenia nie ma znaczenia
        (".JPG", ["ZDJECIE.JPG"]),
        (".gz", ["archiwum.tar.gz"]),  # liczy się ostatnie rozszerzenie
        (".doc", []),
    ],
)
def test_list_files_filters_by_suffix(project, suffix, expected):
    result = list_files(project, suffix)
    assert result == expected, f"list_files('projekt', {suffix!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_list_files_empty_folder(project):
    expected = []
    result = list_files(project / "pusty")
    assert result == expected, f"list_files('projekt/pusty') powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("suffix", ["txt", "jpg", ""])
def test_list_files_rejects_suffix_without_dot(project, suffix):
    with pytest.raises(ValueError):
        list_files(project, suffix)


@pytest.mark.parametrize("suffix", [5, [".txt"]])
def test_list_files_rejects_non_text_suffix(project, suffix):
    with pytest.raises(TypeError):
        list_files(project, suffix)


@pytest.mark.parametrize(
    ("pattern", "expected"),
    [
        (
            "*.txt",
            [
                Path("kopia.txt", "notatki.txt"),
                Path("notatki.txt"),
                Path("plan.txt"),
                Path("zdjecia", "opis.txt"),
                Path("zdjecia", "stare", "szkic.txt"),
            ],
        ),
        ("*.pdf", [Path("raport.pdf")]),
        ("notatki.*", [Path("kopia.txt", "notatki.txt"), Path("notatki.txt")]),
        ("s*", [Path("zdjecia", "stare", "szkic.txt")]),  # folder stare pasuje, ale to nie plik
        ("*.md", []),
    ],
)
def test_find_files(project, pattern, expected):
    result = find_files(project, pattern)
    assert result == expected, f"find_files('projekt', {pattern!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("pattern", "expected"),
    [
        ("*.jpg", [Path("las.jpg"), Path("morze.jpg")]),
        ("*.txt", [Path("opis.txt"), Path("stare", "szkic.txt")]),
    ],
)
def test_find_files_relative_to_given_folder(project, pattern, expected):
    # Ścieżki są względne wobec folderu z argumentu — tu wobec projekt/zdjecia.
    result = find_files(project / "zdjecia", pattern)
    assert result == expected, (
        f"find_files('projekt/zdjecia', {pattern!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("pattern", [None, 5])
def test_find_files_rejects_non_text_pattern(project, pattern):
    with pytest.raises(TypeError):
        find_files(project, pattern)


def test_count_by_suffix(project):
    expected = {"": 2, ".jpg": 3, ".gz": 1, ".txt": 5, ".pdf": 1}
    result = count_by_suffix(project)
    assert result == expected, f"count_by_suffix('projekt') powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_count_by_suffix_subfolder(project):
    expected = {".jpg": 2, ".txt": 2}
    result = count_by_suffix(project / "zdjecia")
    assert result == expected, f"count_by_suffix('projekt/zdjecia') powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_count_by_suffix_empty_folder(project):
    expected = {}
    result = count_by_suffix(project / "pusty")
    assert result == expected, f"count_by_suffix('projekt/pusty') powinno zwrócić {expected!r}, a zwróciło {result!r}"


# Każda z trzech funkcji sprawdza folder tak samo.
FUNCTIONS = [
    pytest.param(list_files, id="list_files"),
    pytest.param(lambda folder: find_files(folder, "*.txt"), id="find_files"),
    pytest.param(count_by_suffix, id="count_by_suffix"),
]


@pytest.mark.parametrize("function", FUNCTIONS)
@pytest.mark.parametrize("folder", ["projekt", None, 42])
def test_functions_reject_non_path(function, folder):
    with pytest.raises(TypeError):
        function(folder)


@pytest.mark.parametrize("function", FUNCTIONS)
def test_functions_reject_missing_folder(project, function):
    with pytest.raises(FileNotFoundError):
        function(project / "nie-ma-mnie")


@pytest.mark.parametrize("function", FUNCTIONS)
def test_functions_reject_file(project, function):
    with pytest.raises(NotADirectoryError):
        function(project / "plan.txt")
