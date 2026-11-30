# Zadanie „Kantor” — uzupełnij funkcje oznaczone TODO.
# Testy uruchamiają korutyny przez asyncio.run() i podstawiają udawane API kantoru jako get_rate.
import asyncio


async def convert(amount, currency, get_rate):
    """Przelicza kwotę w walucie currency na złotówki, zaokrągloną do 2 miejsc.

    await convert(100, "EUR", get_rate) -> 425.0 (przy kursie 4.25)
    Dla "PLN" nie pyta o kurs. TypeError dla nie-liczby, ValueError dla kwoty ujemnej.
    """
    # TODO: sprawdź amount, obsłuż "PLN", a na końcu: rate = await get_rate(currency)
    pass


async def wallet_value(wallet, get_rate):
    """Zwraca wartość portfela {waluta: kwota} w złotówkach, zaokrągloną do 2 miejsc.

    await wallet_value({"EUR": 100, "USD": 10}, get_rate) -> 464.0
    TypeError, jeśli wallet nie jest słownikiem.
    """
    # TODO: przelicz każdą pozycję przez convert (pamiętaj o await) i zsumuj
    pass


def wallet_value_sync(wallet, get_rate):
    """Zwykła funkcja (bez async): uruchamia wallet_value przez asyncio.run() i zwraca wynik."""
    # TODO
    pass
