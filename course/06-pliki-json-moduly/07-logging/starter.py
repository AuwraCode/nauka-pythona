# Import zamówień z logowaniem — uzupełnij kod oznaczony TODO.
# Żadnego print() — wszystkie komunikaty idą przez logger.
import logging
from pathlib import Path

# TODO: utwórz logger modułu przez logging.getLogger(__name__)
logger = None


def parse_order(line):
    """Zamienia linię "klient;kwota" na krotkę: parse_order(" Jan ; 15,99 ") -> ("Jan", 15.99).

    Zły format, pusty klient, kwota niebędąca liczbą albo ujemna -> ValueError.
    line inna niż napis -> TypeError.
    """
    # TODO
    pass


def load_orders(path):
    """Wczytuje zamówienia z pliku i zwraca listę krotek (klient, kwota).

    Puste linie pomija po cichu, błędne pomija z ostrzeżeniem (WARNING).
    Dokładne komunikaty i poziomy wpisów są w treści zadania.
    """
    # TODO
    pass


def total_amount(path):
    """Zwraca sumę kwot z pliku zaokrągloną do 2 miejsc.

    Brak pliku -> logger.exception(...) i wynik 0.0. Inne błędy (np. TypeError) lecą dalej.
    """
    # TODO
    pass
