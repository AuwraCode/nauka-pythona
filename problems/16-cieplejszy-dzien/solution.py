# Do cieplejszego dnia — rozwiązanie wzorcowe (stos monotoniczny).
# Złożoność: O(n) czasu i pamięci — każdy dzień trafia na stos i schodzi z niego najwyżej raz.


def days_until_warmer(temperatures):
    """Zwraca listę: dla każdego dnia liczbę dni do pierwszego cieplejszego (0, gdy go nie ma)."""
    result = [0] * len(temperatures)  # 0 zostaje tam, gdzie cieplejszy dzień nie nadejdzie
    waiting = []  # stos indeksów dni, które wciąż czekają na cieplejszy dzień
    for today, temperature in enumerate(temperatures):
        # Temperatury czekających dni nie rosną od dna stosu do wierzchu, więc wszystkie
        # chłodniejsze od dzisiejszej leżą na wierzchu. Dzisiaj jest dla nich odpowiedzią.
        while waiting and temperatures[waiting[-1]] < temperature:
            day = waiting.pop()
            result[day] = today - day
        waiting.append(today)
    return result
