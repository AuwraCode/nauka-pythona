# Wtyczki ładowane po nazwie modułu — uzupełnij funkcje oznaczone TODO.
import importlib
from pathlib import Path


def load_plugin(module_name):
    """Importuje moduł po nazwie (np. "textplugins.upper") i zwraca go, jeśli ma funkcję run.

    Brak atrybutu run -> AttributeError, run nie jest wywoływalne -> TypeError,
    module_name inne niż napis -> TypeError.
    """
    # TODO: importlib.import_module, hasattr, callable
    pass


def find_plugins(package_name):
    """Zwraca posortowane pełne nazwy modułów .py z folderu pakietu.

    find_plugins("textplugins") -> ["textplugins.broken", ..., "textplugins.upper", ...]
    Pomija __init__.py i nazwy zaczynające się od _. Zwykły moduł zamiast pakietu -> ValueError.
    """
    # TODO: __path__, __file__ i glob("*.py")
    pass


def run_plugins(package_name, text):
    """Wywołuje run(text) każdej poprawnej wtyczki z pakietu.

    Zwraca słownik krótka_nazwa -> wynik, np. {"upper": "ALA", ...}.
    Moduły, których load_plugin nie przyjmie, pomija. text inny niż napis -> TypeError.
    """
    # TODO
    pass
