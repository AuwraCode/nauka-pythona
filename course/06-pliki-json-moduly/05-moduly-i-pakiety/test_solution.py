import sys

import pytest

from solution import find_plugins, load_plugin, run_plugins

# Każdy test dostaje w katalogu tymczasowym świeże pakiety:
#
# textplugins/
# ├── __init__.py
# ├── upper.py          run(text) -> text.upper()
# ├── reverse.py        run(text) -> text[::-1]
# ├── word_count.py     run(text) -> len(text.split())
# ├── _helpers.py       ma run, ale nazwa zaczyna się od _ -> to nie wtyczka
# ├── broken.py         brak funkcji run
# ├── not_callable.py   run = "napis", a nie funkcja
# ├── notes.txt         to nie jest moduł Pythona
# └── extra/            podpakiet
#     ├── __init__.py
#     └── shout.py      run(text) -> text + "!"
# emptyplugins/
# └── __init__.py       pakiet bez wtyczek
PACKAGES = ("textplugins", "emptyplugins")
FILES = {
    ("textplugins", "__init__.py"): '"""Wtyczki do przetwarzania tekstu."""\n',
    ("textplugins", "upper.py"): "def run(text):\n    return text.upper()\n",
    ("textplugins", "reverse.py"): "def run(text):\n    return text[::-1]\n",
    ("textplugins", "word_count.py"): "def run(text):\n    return len(text.split())\n",
    ("textplugins", "_helpers.py"): 'def run(text):\n    return "moduł prywatny"\n',
    ("textplugins", "broken.py"): "VERSION = 2\n",
    ("textplugins", "not_callable.py"): 'run = "to nie jest funkcja"\n',
    ("textplugins", "notes.txt"): "To nie jest moduł.\n",
    ("textplugins", "extra", "__init__.py"): "",
    ("textplugins", "extra", "shout.py"): 'def run(text):\n    return text + "!"\n',
    ("emptyplugins", "__init__.py"): "",
}


def forget_packages():
    """Usuwa testowe pakiety z pamięci podręcznej importów (sys.modules)."""
    for name in list(sys.modules):
        if name.split(".")[0] in PACKAGES:
            del sys.modules[name]


@pytest.fixture(autouse=True)
def plugins(tmp_path, monkeypatch):
    for parts, code in FILES.items():
        path = tmp_path.joinpath(*parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code, encoding="utf-8")
    forget_packages()
    monkeypatch.syspath_prepend(str(tmp_path))  # od teraz `import textplugins` znajdzie pakiet z tmp_path
    yield
    forget_packages()  # następny test zaimportuje pakiety od nowa, ze swojego katalogu


# --- load_plugin ------------------------------------------------------------


@pytest.mark.parametrize(
    ("module_name", "text", "expected"),
    [
        ("textplugins.upper", "Ala ma kota", "ALA MA KOTA"),
        ("textplugins.reverse", "kajak!", "!kajak"),
        ("textplugins.word_count", "Ala ma kota", 3),
        ("textplugins.extra.shout", "hej", "hej!"),
    ],
)
def test_load_plugin_returns_module(module_name, text, expected):
    plugin = load_plugin(module_name)
    name = getattr(plugin, "__name__", None)
    assert name == module_name, f"load_plugin({module_name!r}).__name__ powinno zwrócić {module_name!r}, a zwróciło {name!r}"
    result = plugin.run(text)
    assert result == expected, f"load_plugin({module_name!r}).run({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_load_plugin_uses_import_cache():
    first = load_plugin("textplugins.upper")
    result = first is not None and load_plugin("textplugins.upper") is first
    assert result == True, (
        f"load_plugin('textplugins.upper') is load_plugin('textplugins.upper') powinno zwrócić True, a zwróciło {result!r}"
    )
    result = first is not None and sys.modules.get("textplugins.upper") is first
    assert result == True, f"sys.modules['textplugins.upper'] is load_plugin(...) powinno zwrócić True, a zwróciło {result!r}"


@pytest.mark.parametrize("module_name", ["textplugins.broken", "math"])
def test_load_plugin_rejects_module_without_run(module_name):
    with pytest.raises(AttributeError):
        load_plugin(module_name)


def test_load_plugin_rejects_run_that_is_not_callable():
    with pytest.raises(TypeError):
        load_plugin("textplugins.not_callable")


@pytest.mark.parametrize("module_name", ["textplugins.nie_ma_mnie", "nie_ma_takiego_pakietu", "textplugins.upper.py"])
def test_load_plugin_missing_module(module_name):
    with pytest.raises(ModuleNotFoundError):
        load_plugin(module_name)


def test_load_plugin_rejects_empty_name():
    with pytest.raises(ValueError):
        load_plugin("")


@pytest.mark.parametrize("module_name", [None, 42, ["textplugins.upper"]])
def test_load_plugin_rejects_non_text(module_name):
    with pytest.raises(TypeError):
        load_plugin(module_name)


# --- find_plugins -----------------------------------------------------------


@pytest.mark.parametrize(
    ("package_name", "expected"),
    [
        (
            "textplugins",
            [
                "textplugins.broken",
                "textplugins.not_callable",
                "textplugins.reverse",
                "textplugins.upper",
                "textplugins.word_count",
            ],
        ),
        ("textplugins.extra", ["textplugins.extra.shout"]),  # podpakiet też jest pakietem
        ("emptyplugins", []),
    ],
)
def test_find_plugins(package_name, expected):
    result = find_plugins(package_name)
    assert result == expected, f"find_plugins({package_name!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("package_name", ["textplugins.upper", "math"])
def test_find_plugins_rejects_plain_module(package_name):
    with pytest.raises(ValueError):
        find_plugins(package_name)


def test_find_plugins_missing_package():
    with pytest.raises(ModuleNotFoundError):
        find_plugins("nie_ma_takiego_pakietu")


@pytest.mark.parametrize("package_name", [None, 3.14])
def test_find_plugins_rejects_non_text(package_name):
    with pytest.raises(TypeError):
        find_plugins(package_name)


# --- run_plugins ------------------------------------------------------------


@pytest.mark.parametrize(
    ("package_name", "text", "expected"),
    [
        ("textplugins", "Ala ma kota", {"reverse": "atok am alA", "upper": "ALA MA KOTA", "word_count": 3}),
        ("textplugins", "", {"reverse": "", "upper": "", "word_count": 0}),
        ("textplugins.extra", "hej", {"shout": "hej!"}),
        ("emptyplugins", "hej", {}),
    ],
)
def test_run_plugins(package_name, text, expected):
    result = run_plugins(package_name, text)
    assert result == expected, f"run_plugins({package_name!r}, {text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("text", [None, 42])
def test_run_plugins_rejects_non_text(text):
    with pytest.raises(TypeError):
        run_plugins("textplugins", text)


def test_run_plugins_missing_package():
    with pytest.raises(ModuleNotFoundError):
        run_plugins("nie_ma_takiego_pakietu", "hej")
