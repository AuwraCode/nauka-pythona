# Raport sprzedaży z pliku CSV — uzupełnij funkcje oznaczone TODO.
# Pliki CSV otwieraj z encoding="utf-8" i newline="".
import csv
from pathlib import Path


def read_sales(path, delimiter=","):
    """Wczytuje sprzedaż z pliku CSV z kolumnami product, quantity, price.

    Zwraca listę słowników: [{"product": "Chleb", "quantity": 2, "price": 4.5}, ...]
    quantity -> int, price -> float (także z przecinkiem: "4,50"), product bez spacji na brzegach.
    Pusty plik -> []. Brak wymaganej kolumny -> ValueError. path inne niż Path -> TypeError.
    """
    # TODO: csv.DictReader i reader.fieldnames
    pass


def summarize(sales):
    """Zwraca listę krotek (produkt, łączna_ilość, przychód) dla każdego produktu.

    Przychód = suma quantity * price, zaokrąglona do 2 miejsc.
    Kolejność: od największego przychodu, przy remisie alfabetycznie po nazwie.
    """
    # TODO
    pass


def write_report(path, sales):
    """Zapisuje raport CSV z kolumnami product, quantity, revenue i zwraca liczbę wierszy z danymi.

    Wiersze w kolejności z summarize, revenue zawsze z dwoma miejscami po przecinku ("2.00").
    """
    # TODO: csv.DictWriter, writeheader(), writerow()
    pass
