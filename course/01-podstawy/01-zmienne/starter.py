# Zadanie „Paragon” — uzupełnij funkcje oznaczone TODO.
# Testy uruchomisz przyciskiem „Uruchom testy”.


def gross_price(net, vat_rate):
    """Zwraca cenę brutto zaokrągloną do 2 miejsc po przecinku.

    gross_price(100, 0.23) -> 123.0
    """
    # TODO: policz net * (1 + vat_rate) i zaokrąglij wynik funkcją round()
    pass


def format_pln(amount):
    """Zwraca kwotę jako napis: format_pln(12.5) -> "12.50 zł".

    Zgłasza TypeError, jeśli amount nie jest liczbą (int ani float).
    """
    # TODO
    pass


def parse_amount(text):
    """Zamienia napis z kwotą na float: parse_amount(" 12,50 ") -> 12.5.

    Zgłasza TypeError, jeśli text nie jest napisem.
    """
    # TODO
    pass


def receipt_line(name, net, vat_rate):
    """Zwraca linię paragonu: receipt_line("Chleb", 5, 0.23) -> "Chleb: 6.15 zł".

    Wykorzystaj gross_price i format_pln.
    """
    # TODO
    pass
