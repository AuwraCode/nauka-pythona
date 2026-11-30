## Podpowiedź 1

`load_plugin` to cztery kroki: sprawdź typ nazwy, `module = importlib.import_module(module_name)`,
potem dwa warunki — `hasattr(module, "run")` (jeśli nie: `AttributeError`) i `callable(module.run)`
(jeśli nie: `TypeError`) — i na końcu `return module`. Brakujący moduł i pustą nazwę obsłuży samo
`import_module`, nie musisz ich sprawdzać.

## Podpowiedź 2

W `find_plugins` zaimportuj pakiet tak samo jak moduł. Pakiet rozpoznasz po `hasattr(package, "__path__")`.
Jego folder to `Path(package.__file__).parent` (bo `__file__` pakietu wskazuje `__init__.py`).
Przejdź pętlą po `folder.glob("*.py")`, pomiń nazwy zaczynające się od `"_"`, a do listy dopisuj
`f"{package_name}.{path.stem}"`. Zwróć posortowaną listę.

## Podpowiedź 3

W `run_plugins` po sprawdzeniu `text` przejdź po `find_plugins(package_name)`. Wywołanie `load_plugin(name)`
umieść w `try` i w `except (AttributeError, TypeError): continue` — wtedy zepsute moduły po prostu odpadną.
Krótką nazwę wyciągniesz z pełnej przez `name.rpartition(".")[2]` (albo z `plugin.__name__`),
a wynik to `plugin.run(text)`.
