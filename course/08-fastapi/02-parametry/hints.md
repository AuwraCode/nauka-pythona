## Podpowiedź 1

Walidację robi za Ciebie sygnatura funkcji. Parametr z typem `Genre | None = None` przyjmie tylko gatunek
z enuma albo nic, `Literal["id", "title", "year"]` — tylko te trzy napisy, a
`Annotated[int, Query(ge=1, le=20)] = 5` — liczbę od 1 do 20 z domyślną piątką. Złe wartości FastAPI
odrzuci kodem 422, zanim Twoja funkcja w ogóle się wykona.

## Podpowiedź 2

W `/books` przetwarzaj listę etapami: zacznij od `books = BOOKS`, potem dla każdego podanego filtra
(`if genre is not None:`) zawęź ją list comprehension, następnie posortuj przez
`sorted(books, key=lambda book: book[sort])`, a na końcu utnij wycinkiem `[:limit]`.

## Podpowiedź 3

Dekadę zadeklaruj jako `decade: Annotated[int, Path(multiple_of=10)]` i zwróć książki spełniające
`decade <= book["year"] < decade + 10`. W `/search` zamień `q` i przeszukiwane napisy na małe litery
(`.lower()`) i sprawdzaj `phrase in book["title"].lower() or phrase in book["author"].lower()`.
