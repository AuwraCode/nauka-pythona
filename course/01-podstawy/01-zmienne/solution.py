# Rozwiązanie wzorcowe — zadanie „Paragon”.


def gross_price(net, vat_rate):
    """Zwraca cenę brutto zaokrągloną do 2 miejsc po przecinku."""
    gross = net * (1 + vat_rate)  # dla złych typów (str, None) Python sam zgłosi TypeError
    return round(gross, 2)


def format_pln(amount):
    """Zwraca kwotę jako napis: 12.5 -> "12.50 zł"."""
    # Bez tego sprawdzenia napis "12.5" dałby ValueError (format .2f nie działa na str),
    # a zadanie wymaga TypeError dla każdego typu innego niż liczba.
    if not isinstance(amount, (int, float)):
        raise TypeError(f"amount musi być liczbą, a jest typu {type(amount).__name__}")
    return f"{amount:.2f} zł"


def parse_amount(text):
    """Zamienia napis z kwotą na float: " 12,50 " -> 12.5."""
    if not isinstance(text, str):
        raise TypeError(f"text musi być napisem, a jest typu {type(text).__name__}")
    normalized = text.strip().replace(",", ".")
    return float(normalized)  # "abc" albo "" -> ValueError zgłoszony przez float()


def receipt_line(name, net, vat_rate):
    """Zwraca linię paragonu: ("Chleb", 5, 0.23) -> "Chleb: 6.15 zł"."""
    price = gross_price(net, vat_rate)
    return f"{name}: {format_pln(price)}"
