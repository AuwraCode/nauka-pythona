## Podpowiedź 1

W `initials` użyj `full_name.split()` **bez argumentu** — sam poradzi sobie z nadmiarowymi spacjami
i pustym napisem. Pierwsza litera słowa to `word[0]`; zamień ją na wielką i dopisz kropkę.

## Podpowiedź 2

W `is_palindrome` zbuduj nowy napis tylko ze znaków, dla których `char.isalnum()` jest prawdziwe —
od razu małymi literami. Potem porównaj go z jego odwróceniem: `cleaned[::-1]`.

## Podpowiedź 3

W `mask_card_number` najpierw policz cyfry w całym numerze — wtedy wiesz, ile pierwszych cyfr
zamaskować (`liczba cyfr - 4`). W drugiej pętli idź znak po znaku: cyfrę zamieniaj na `*`, dopóki
licznik cyfr do zamaskowania jest większy od zera; każdy inny znak przepisuj bez zmian.
