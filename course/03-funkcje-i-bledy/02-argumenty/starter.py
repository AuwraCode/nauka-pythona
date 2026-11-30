# Argumenty funkcji — uzupełnij funkcje oznaczone TODO.
# Uwaga: dwa nagłówki poniżej trzeba poprawić — szczegóły w treści zadania.


def format_price(amount, currency="zł", decimals=2):
    """Zwraca cenę jako napis: format_price(12.5) -> "12.50 zł".

    currency i decimals można podać tylko z nazwą: format_price(12.5, currency="EUR").
    TypeError dla nie-liczby i dla decimals innego niż int; ValueError dla ujemnego decimals.
    """
    # TODO: popraw nagłówek tak, żeby currency i decimals były tylko nazwane, potem napisz ciało
    pass


def build_url(base, *segments, **params):
    """Skleja adres z bazy, segmentów ścieżki i parametrów zapytania.

    build_url("https://sklep.pl", "szukaj", q="laptop", page=2)
    -> "https://sklep.pl/szukaj?q=laptop&page=2"
    Parametry o wartości None są pomijane.
    """
    # TODO
    pass


def add_tag(tag, tags=[]):
    """Dopisuje tag (bez spacji na brzegach, małymi literami) do listy tags i zwraca tę listę.

    add_tag("Python") -> ["python"]; tag już obecny na liście nie jest dopisywany drugi raz.
    Bez argumentu tags każde wywołanie zaczyna od nowej, pustej listy.
    """
    # TODO: ten nagłówek ma pułapkę z lekcji — popraw go, potem napisz ciało
    pass
