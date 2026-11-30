## Podpowiedź 1

Zacznij od tabeli, z której pochodzi „główny” wiersz wyniku: w `loans_of_reader`
i `books_on_loan` to `loans` (jedno wypożyczenie = jeden wiersz), a w `reader_activity`
i `never_borrowed` — `readers` i `books`, bo tam mają się pojawić także wiersze bez pary.
Tytuł dołączysz przez `JOIN books AS b ON b.id = l.book_id`, a czytelnika — kolejnym `JOIN`.

## Podpowiedź 2

W `reader_activity` potrzebujesz `LEFT JOIN loans` i `GROUP BY r.id`. Liczysz `COUNT(l.id)`,
a nie `COUNT(*)` — inaczej czytelnik bez wypożyczeń dostanie 1. W `never_borrowed` po
`LEFT JOIN` zostaw tylko wiersze, w których kolumna z `loans` jest `NULL`.

## Podpowiedź 3

Warunek na datę w `reader_activity` wstaw do `ON`, obok warunku łączącego:
`ON l.reader_id = r.id AND l.loaned_on >= ?`. W `WHERE` odrzuciłby czytelników,
którzy od tej daty nic nie wypożyczyli. Sortowanie: `ORDER BY` alias liczby malejąco, potem `r.name`.
