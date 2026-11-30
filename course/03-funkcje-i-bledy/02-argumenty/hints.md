## Podpowiedź 1

Zacznij od nagłówków. W `format_price` wstaw samą gwiazdkę `*` między `amount` a `currency` — wszystko
po niej da się podać tylko z nazwą. W `add_tag` zamień `tags=[]` na `tags=None`, a nową listę twórz
dopiero w ciele funkcji, przy każdym wywołaniu osobno.

## Podpowiedź 2

Precyzję formatu możesz wziąć ze zmiennej: `f"{amount:.{decimals}f}"`. Pamiętaj o kolejności sprawdzeń:
najpierw typy (z osobnym warunkiem na `bool`), potem `decimals < 0`. W `add_tag` sprawdź
`if tags is None:` — nie `if not tags:`, bo pusta lista podana przez wywołującego też jest „fałszywa”,
a ma zostać uzupełniona, a nie podmieniona na nową.

## Podpowiedź 3

W `build_url` zacznij od `url = base.rstrip("/")`. `segments` to krotka — w pętli sprawdź typ każdego
segmentu i doklejaj `"/" + str(segment).strip("/")`. `params` to słownik: zbierz w liście napisy
`f"{key}={value}"` dla wartości, które nie są `None`, a jeśli lista nie jest pusta, doklej
`"?" + "&".join(lista)`.
