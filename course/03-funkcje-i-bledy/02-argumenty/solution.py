# Rozwiązanie wzorcowe — argumenty funkcji (sklep internetowy).


def is_int(value):
    """True dla int, ale nie dla bool (isinstance(True, int) też zwraca True)."""
    return isinstance(value, int) and not isinstance(value, bool)


def format_price(amount: float, *, currency: str = "zł", decimals: int = 2) -> str:
    """Zwraca cenę jako napis: format_price(12.5) -> "12.50 zł"."""
    # Gwiazdka w nagłówku: currency i decimals można podać tylko z nazwą,
    # więc format_price(12.5, "EUR") kończy się TypeError zgłoszonym przez samego Pythona.
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise TypeError(f"amount musi być liczbą, a jest typu {type(amount).__name__}")
    if not is_int(decimals):
        raise TypeError(f"decimals musi być typu int, a jest typu {type(decimals).__name__}")
    if decimals < 0:
        raise ValueError("decimals nie może być ujemne")
    return f"{amount:.{decimals}f} {currency}"  # precyzja formatu wzięta ze zmiennej


def build_url(base: str, *segments: str | int, **params: str | int | None) -> str:
    """Skleja adres: build_url("https://sklep.pl", "szukaj", q="tv") -> "https://sklep.pl/szukaj?q=tv"."""
    if not isinstance(base, str):
        raise TypeError(f"base musi być napisem, a jest typu {type(base).__name__}")
    url = base.rstrip("/")
    if not url:
        raise ValueError("base nie może być pusty")

    # segments to krotka wszystkich nadmiarowych argumentów pozycyjnych.
    for segment in segments:
        if not (isinstance(segment, str) or is_int(segment)):
            raise TypeError(f"segment musi być napisem albo int, a jest typu {type(segment).__name__}")
        url += "/" + str(segment).strip("/")

    # params to słownik argumentów nazwanych — w kolejności, w jakiej je podano.
    pairs = []
    for key, value in params.items():
        if value is not None:  # None = „parametr pominięty”
            pairs.append(f"{key}={value}")
    if pairs:
        url += "?" + "&".join(pairs)
    return url


def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    """Dopisuje znormalizowany tag do listy (bez duplikatów) i zwraca tę listę."""
    if not isinstance(tag, str):
        raise TypeError(f"tag musi być napisem, a jest typu {type(tag).__name__}")
    normalized = tag.strip().lower()
    if not normalized:
        raise ValueError("tag nie może być pusty")  # błąd, zanim dotkniemy listy
    # `is None`, a nie `not tags`: pusta lista podana przez wywołującego ma zostać użyta.
    if tags is None:
        tags = []  # nowa lista przy każdym wywołaniu bez argumentu tags
    if normalized not in tags:
        tags.append(normalized)
    return tags
