import pytest

from solution import build_order


@pytest.mark.parametrize(
    ("dependencies", "expected"),
    [
        (
            {"app": ["db", "log"], "db": ["config"], "log": ["config"]},
            ["config", "db", "log", "app"],
        ),
        # a staje się gotowy po b i wyprzedza c, który czekał dłużej
        ({"b": [], "c": [], "a": ["b"]}, ["b", "a", "c"]),
        ({"x": ["y"], "y": ["x"]}, None),
        ({}, []),
        ({"solo": []}, ["solo"]),
        ({"app": ["db"]}, ["db", "app"]),  # db występuje tylko jako zależność
        ({"x": ["x"]}, None),  # moduł potrzebuje sam siebie
        # Cykl core <-> util blokuje app, choć docs da się zbudować.
        ({"app": ["core"], "core": ["util"], "util": ["core"], "docs": []}, None),
        ({"zeta": [], "alfa": [], "mi": []}, ["alfa", "mi", "zeta"]),
        ({"d": ["c"], "c": ["b"], "b": ["a"]}, ["a", "b", "c", "d"]),
        (
            {"web": ["api", "ui"], "api": ["auth", "db"], "ui": ["auth"], "auth": [], "db": []},
            ["auth", "db", "api", "ui", "web"],
        ),
        ({"login": [], "log": []}, ["log", "login"]),
        ({"report": ["charts", "data"], "charts": ["data"]}, ["data", "charts", "report"]),
    ],
)
def test_build_order(dependencies, expected):
    call = f"build_order({dependencies!r})"
    # kopia — dane testu zostają nietknięte
    result = build_order({module: list(needs) for module, needs in dependencies.items()})
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
