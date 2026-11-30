## Podpowiedź 1

W `read_sales` po sprawdzeniu typu otwórz plik (`encoding="utf-8"`, `newline=""`) i utwórz
`reader = csv.DictReader(file, delimiter=delimiter)`. Zanim zaczniesz pętlę, obejrzyj `reader.fieldnames`:
`None` oznacza pusty plik (zwróć `[]`), a gdy któregoś z trzech wymaganych napisów nie ma na tej liście —
zgłoś `ValueError`. W pętli buduj nowy słownik z trzema kluczami: `row["product"].strip()`,
`int(row["quantity"])` i `float(row["price"].replace(",", "."))`.

## Podpowiedź 2

W `summarize` zbieraj sumy w słowniku `produkt -> [ilość, przychód]`: przy pierwszym spotkaniu produktu
wstaw `[0, 0.0]`, potem dodawaj `quantity` i `quantity * price`. Na końcu zamień go na listę krotek
`(produkt, ilość, round(przychód, 2))` i posortuj z `key=lambda row: (-row[2], row[0])` — minus daje
kolejność malejącą po przychodzie, a nazwa rozstrzyga remisy.

## Podpowiedź 3

W `write_report` najpierw wywołaj `summarize(sales)`, a dopiero potem otwórz plik w trybie `"w"`
(z `newline=""`). Utwórz `csv.DictWriter(file, fieldnames=["product", "quantity", "revenue"])`, wywołaj
`writeheader()`, a dla każdej krotki `writerow({...})` z przychodem sformatowanym przez `f"{revenue:.2f}"`.
Zwróć długość listy z `summarize`.
