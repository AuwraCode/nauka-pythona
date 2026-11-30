# Rozwiązanie wzorcowe — wtyczki ładowane po nazwie modułu.
import importlib
from pathlib import Path


def load_plugin(module_name):
    """Importuje moduł o podanej nazwie i sprawdza, czy ma funkcję run."""
    if not isinstance(module_name, str):
        raise TypeError(f"module_name musi być napisem, a jest typu {type(module_name).__name__}")
    # Brak modułu -> ModuleNotFoundError, pusta nazwa -> ValueError (oba zgłasza import_module).
    # Moduł zaimportowany wcześniej import_module bierze z sys.modules, bez ponownego wykonania.
    module = importlib.import_module(module_name)
    if not hasattr(module, "run"):
        raise AttributeError(f"moduł {module_name} nie ma funkcji run")
    if not callable(module.run):
        raise TypeError(f"run w module {module_name} nie jest funkcją")
    return module


def find_plugins(package_name):
    """Zwraca posortowane pełne nazwy modułów .py leżących w pakiecie (bez nazw zaczynających się od _)."""
    if not isinstance(package_name, str):
        raise TypeError(f"package_name musi być napisem, a jest typu {type(package_name).__name__}")
    package = importlib.import_module(package_name)
    if not hasattr(package, "__path__"):  # tylko pakiety mają __path__
        raise ValueError(f"{package_name} to zwykły moduł, a nie pakiet")
    folder = Path(package.__file__).parent  # __file__ pakietu wskazuje jego __init__.py
    names = []
    for path in folder.glob("*.py"):
        if not path.name.startswith("_"):  # pomija __init__.py i moduły „prywatne”
            names.append(f"{package_name}.{path.stem}")
    return sorted(names)


def run_plugins(package_name, text):
    """Uruchamia run(text) każdej poprawnej wtyczki z pakietu; zwraca słownik krótka_nazwa -> wynik."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    results = {}
    for name in find_plugins(package_name):
        try:
            plugin = load_plugin(name)
        except (AttributeError, TypeError):
            continue  # moduł bez poprawnej funkcji run to nie wtyczka — pomijamy go
        short_name = plugin.__name__.rpartition(".")[2]  # "textplugins.upper" -> "upper"
        results[short_name] = plugin.run(text)
    return results
