# Menu kawiarni — uzupełnij miejsca oznaczone TODO.

from fastapi import FastAPI

# Dane menu — nie zmieniaj ich (testy sprawdzają dokładnie te pozycje).
MENU = [
    {"name": "espresso", "price": 9.0, "vegan": True},
    {"name": "cappuccino", "price": 13.5, "vegan": False},
    {"name": "latte owsiane", "price": 15.0, "vegan": True},
    {"name": "sernik", "price": 16.0, "vegan": False},
    {"name": "sorbet malinowy", "price": 11.0, "vegan": True},
]


def price_stats(items: list[dict]) -> dict:
    """Zwraca statystyki cen pozycji.

    price_stats([{"price": 4.0}, {"price": 5.0}, {"price": 7.5}])
    -> {"count": 3, "min_price": 4.0, "max_price": 7.5, "average_price": 5.5}

    Średnia zaokrąglona do 2 miejsc. Dla pustej listy zgłasza ValueError.
    """
    # TODO
    pass


def create_app() -> FastAPI:
    """Tworzy nową aplikację z endpointami menu (wszystkie GET, kod 200).

    GET /            -> {"message": "Witaj w kawiarni!"}
    GET /menu        -> całe MENU
    GET /menu/vegan  -> tylko pozycje wegańskie
    GET /menu/names  -> nazwy posortowane alfabetycznie
    GET /menu/stats  -> price_stats(MENU)
    """
    app = FastAPI()

    # TODO: dodaj endpointy tutaj — w środku fabryki, przed return, np.:
    # @app.get("/")
    # def home():
    #     return {...}

    return app
