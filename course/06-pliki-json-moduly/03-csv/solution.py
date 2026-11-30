# Rozwiązanie wzorcowe — raport sprzedaży z pliku CSV.
import csv
from pathlib import Path

REQUIRED_COLUMNS = ["product", "quantity", "price"]
REPORT_COLUMNS = ["product", "quantity", "revenue"]


def read_sales(path, delimiter=","):
    """Wczytuje sprzedaż z pliku CSV jako listę słowników z przekonwertowanymi typami."""
    if not isinstance(path, Path):
        raise TypeError(f"path musi być obiektem Path, a jest typu {type(path).__name__}")
    sales = []
    # newline="" — końce linii obsługuje moduł csv (pola w cudzysłowach mogą je zawierać)
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, delimiter=delimiter)
        if reader.fieldnames is None:  # pusty plik — nie ma nawet nagłówka
            return sales
        missing = [name for name in REQUIRED_COLUMNS if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"w pliku brakuje kolumn: {', '.join(missing)}")
        for row in reader:
            # Z CSV wszystko przychodzi jako napis — typy zamieniamy sami.
            # int() i float() same zgłoszą ValueError dla "dwa" albo "".
            sales.append(
                {
                    "product": row["product"].strip(),
                    "quantity": int(row["quantity"]),
                    "price": float(row["price"].replace(",", ".")),  # "4,50" -> 4.5
                }
            )
    return sales


def summarize(sales):
    """Zwraca listę krotek (produkt, łączna_ilość, przychód) posortowaną od największego przychodu."""
    totals = {}  # produkt -> [ilość, przychód]
    for sale in sales:  # dla None Python sam zgłosi TypeError
        product = sale["product"]
        if product not in totals:
            totals[product] = [0, 0.0]
        totals[product][0] += sale["quantity"]
        totals[product][1] += sale["quantity"] * sale["price"]
    rows = [(product, quantity, round(revenue, 2)) for product, (quantity, revenue) in totals.items()]
    # Najpierw przychód malejąco (minus odwraca kolejność), przy remisie nazwa alfabetycznie.
    rows.sort(key=lambda row: (-row[2], row[0]))
    return rows


def write_report(path, sales):
    """Zapisuje raport CSV (product, quantity, revenue) i zwraca liczbę wierszy z danymi."""
    if not isinstance(path, Path):
        raise TypeError(f"path musi być obiektem Path, a jest typu {type(path).__name__}")
    rows = summarize(sales)  # liczymy przed otwarciem pliku — złe dane nie wyczyszczą raportu
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=REPORT_COLUMNS)
        writer.writeheader()
        for product, quantity, revenue in rows:
            # przecinki i cudzysłowy w nazwie produktu DictWriter obsłuży sam (cudzysłowami)
            writer.writerow({"product": product, "quantity": quantity, "revenue": f"{revenue:.2f}"})
    return len(rows)
