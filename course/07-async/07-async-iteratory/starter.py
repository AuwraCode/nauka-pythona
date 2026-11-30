# Zadanie „Paginowane API” — uzupełnij funkcje oznaczone TODO.
# paginate i batched to asynchroniczne generatory (async def + yield), take to zwykła korutyna.


async def paginate(fetch_page):
    """Oddaje po jednym elementy ze stron 1, 2, 3… aż do pierwszej pustej strony.

    Następną stronę pobiera dopiero wtedy, gdy są potrzebne kolejne elementy.
    TypeError, jeśli fetch_page zwróci coś innego niż listę.
    """
    # TODO: page = await fetch_page(number) ... yield item
    # Dwie linijki poniżej to zaślepka: samotny yield sprawia, że funkcja już teraz jest
    # (pustym) asynchronicznym generatorem. Zastąp je swoim kodem.
    return
    yield


async def take(source, n):
    """Zwraca listę pierwszych n elementów asynchronicznego źródła — ani jednego więcej.

    TypeError dla n niebędącego int, ValueError dla n < 0.
    """
    # TODO: async for item in source: ...
    pass


async def batched(source, size):
    """Oddaje listy po size kolejnych elementów źródła (ostatnia może być krótsza).

    TypeError dla size niebędącego int, ValueError dla size < 1.
    """
    # TODO — i usuń zaślepkę poniżej
    return
    yield
