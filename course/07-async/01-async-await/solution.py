# Rozwiązanie wzorcowe — zadanie „Kantor”.
import asyncio


async def convert(amount, currency, get_rate):
    """Przelicza kwotę w walucie currency na złotówki, zaokrągloną do 2 miejsc."""
    # Dane sprawdzamy, zanim w ogóle zapytamy kantor o kurs.
    if not isinstance(amount, (int, float)):
        raise TypeError(f"amount musi być liczbą, a jest typu {type(amount).__name__}")
    if amount < 0:
        raise ValueError("amount nie może być ujemne")
    if currency == "PLN":
        return round(amount, 2)  # kurs złotówki to 1 — nie ma o co pytać
    rate = await get_rate(currency)  # await daje liczbę; bez niego byłaby korutyna
    return round(amount * rate, 2)  # KeyError z get_rate (nieznana waluta) leci dalej sam


async def wallet_value(wallet, get_rate):
    """Zwraca wartość portfela {waluta: kwota} w złotówkach, zaokrągloną do 2 miejsc."""
    if not isinstance(wallet, dict):
        raise TypeError(f"wallet musi być słownikiem, a jest typu {type(wallet).__name__}")
    total = 0.0
    for currency, amount in wallet.items():
        # Kolejne await czekają jedno po drugim: najpierw jeden kurs, potem następny.
        total += await convert(amount, currency, get_rate)
    return round(total, 2)


def wallet_value_sync(wallet, get_rate):
    """Zwykła funkcja: uruchamia wallet_value przez asyncio.run() i zwraca wynik."""
    # asyncio.run tworzy pętlę zdarzeń, czeka na korutynę i oddaje jej wynik.
    return asyncio.run(wallet_value(wallet, get_rate))
