# Rozwiązanie wzorcowe — zadanie „Paginowane API”.


async def paginate(fetch_page):
    """Asynchroniczny generator: elementy ze stron 1, 2, 3… aż do pierwszej pustej strony."""
    number = 1
    while True:
        # Ten kod rusza dopiero wtedy, gdy konsument poprosi o kolejny element —
        # dlatego następna strona nie jest pobierana na zapas.
        page = await fetch_page(number)
        if not isinstance(page, list):
            raise TypeError(f"fetch_page({number}) musi zwrócić listę, a zwróciło {type(page).__name__}")
        if not page:  # tylko pusta strona kończy dane — elementy 0 albo None to zwykłe elementy
            return
        for item in page:
            yield item  # generator zamiera tu, aż konsument poprosi o następny element
        number += 1


async def take(source, n):
    """Zwraca listę pierwszych n elementów asynchronicznego źródła."""
    if not isinstance(n, int):
        raise TypeError(f"n musi być typu int, a jest typu {type(n).__name__}")
    if n < 0:
        raise ValueError("n nie może być ujemne")
    items = []
    if n == 0:
        return items  # nie prosimy źródła o ani jeden element
    async for item in source:  # zwykła lista albo None -> TypeError zgłoszony przez async for
        items.append(item)
        if len(items) == n:
            break  # sprawdzenie zaraz po dopisaniu — źródło nie wyda elementu n+1
    return items


async def batched(source, size):
    """Asynchroniczny generator: listy po size kolejnych elementów (ostatnia może być krótsza)."""
    # W generatorze ta walidacja wykona się przy pobraniu pierwszego elementu.
    if not isinstance(size, int):
        raise TypeError(f"size musi być typu int, a jest typu {type(size).__name__}")
    if size < 1:
        raise ValueError("size musi być co najmniej 1")
    batch = []
    async for item in source:
        batch.append(item)
        if len(batch) == size:
            yield batch  # pełna paczka idzie od razu do konsumenta
            batch = []  # nowa lista — konsument zatrzymał poprzednią
    if batch:
        yield batch  # niepełna reszta na końcu
