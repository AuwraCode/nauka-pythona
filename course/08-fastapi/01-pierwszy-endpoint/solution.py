# Rozwiązanie wzorcowe — menu kawiarni.

from fastapi import FastAPI

# Dane menu — endpointy je czytają, ale nigdy nie zmieniają.
MENU = [
    {"name": "espresso", "price": 9.0, "vegan": True},
    {"name": "cappuccino", "price": 13.5, "vegan": False},
    {"name": "latte owsiane", "price": 15.0, "vegan": True},
    {"name": "sernik", "price": 16.0, "vegan": False},
    {"name": "sorbet malinowy", "price": 11.0, "vegan": True},
]


def price_stats(items: list[dict]) -> dict:
    """Zwraca liczbę pozycji, najniższą, najwyższą i średnią cenę (średnia zaokrąglona do 2 miejsc)."""
    if not items:
        # Średnia z niczego nie istnieje — lepiej zgłosić błąd niż dzielić przez zero.
        raise ValueError("lista pozycji nie może być pusta")
    prices = [item["price"] for item in items]
    return {
        "count": len(prices),
        "min_price": min(prices),
        "max_price": max(prices),
        "average_price": round(sum(prices) / len(prices), 2),
    }


def create_app() -> FastAPI:
    """Tworzy nową aplikację z endpointami menu."""
    app = FastAPI()

    @app.get("/")
    def home() -> dict:
        return {"message": "Witaj w kawiarni!"}

    @app.get("/menu")
    def menu() -> list[dict]:
        return MENU

    @app.get("/menu/vegan")
    def vegan_menu() -> list[dict]:
        return [item for item in MENU if item["vegan"]]

    @app.get("/menu/names")
    def menu_names() -> list[str]:
        # sorted() tworzy nową listę — MENU zostaje w oryginalnej kolejności.
        return sorted(item["name"] for item in MENU)

    @app.get("/menu/stats")
    def menu_stats() -> dict:
        # Endpoint jest „cienki”: całe liczenie robi zwykła funkcja, którą łatwo przetestować.
        return price_stats(MENU)

    return app
