# Rozwiązanie wzorcowe — import zamówień z logowaniem.
import logging
from pathlib import Path

# Logger modułu: nazwę bierze z __name__, więc w testach to "solution".
# Tu go tylko tworzymy — konfiguracja (poziom, format, plik) należy do aplikacji, nie do tego modułu.
logger = logging.getLogger(__name__)


def parse_order(line):
    """Zamienia linię "klient;kwota" na krotkę (klient, kwota)."""
    if not isinstance(line, str):
        raise TypeError(f"line musi być napisem, a jest typu {type(line).__name__}")
    parts = line.split(";")
    if len(parts) != 2:
        raise ValueError(f"linia musi mieć postać klient;kwota: {line!r}")
    customer = parts[0].strip()
    if not customer:
        raise ValueError(f"brak nazwy klienta: {line!r}")
    amount = float(parts[1].strip().replace(",", "."))  # "abc" albo "" -> ValueError z float()
    if amount < 0:
        raise ValueError(f"kwota nie może być ujemna: {line!r}")
    return customer, amount


def load_orders(path):
    """Wczytuje zamówienia z pliku; błędne linie pomija i loguje ostrzeżenie."""
    if not isinstance(path, Path):
        raise TypeError(f"path musi być obiektem Path, a jest typu {type(path).__name__}")
    # %s i %d zamiast f-stringa: tekst zostanie złożony tylko wtedy, gdy wpis ktoś naprawdę zapisze.
    logger.info("Wczytuję zamówienia z pliku %s", path.name)
    orders = []
    skipped = 0
    with open(path, encoding="utf-8") as file:  # brak pliku -> FileNotFoundError leci dalej
        for number, line in enumerate(file, start=1):
            text = line.strip()
            if not text:
                continue  # puste linie pomijamy po cichu
            try:
                customer, amount = parse_order(text)
            except ValueError:
                skipped += 1
                logger.warning("Pominięto linię %d: %r", number, text)
                continue
            logger.debug("Linia %d: %s, %.2f zł", number, customer, amount)  # szczegóły dla debugowania
            orders.append((customer, amount))
    logger.info("Wczytano zamówień: %d, pominięto linii: %d", len(orders), skipped)
    return orders


def total_amount(path):
    """Zwraca sumę kwot zamówień z pliku; gdy pliku nie ma, loguje błąd i zwraca 0.0."""
    try:
        orders = load_orders(path)
    except FileNotFoundError:  # tylko ten wyjątek — TypeError dla złego argumentu ma polecieć dalej
        # exception() = poziom ERROR + traceback wyjątku obsługiwanego w tym bloku except
        logger.exception("Nie można policzyć sumy, brak pliku %s", path.name)
        return 0.0
    return round(sum(amount for _, amount in orders), 2)
