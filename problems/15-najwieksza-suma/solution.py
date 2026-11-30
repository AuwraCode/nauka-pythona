# Największa suma fragmentu — rozwiązanie wzorcowe (algorytm Kadane).
# Złożoność: O(n) czasu, O(1) pamięci.


def max_subarray(numbers):
    """Zwraca krotkę (suma, start, koniec) fragmentu o największej sumie; koniec włącznie."""
    best_sum, best_start, best_end = numbers[0], 0, 0
    # current_sum to największa suma fragmentu, który kończy się na bieżącym indeksie,
    # a current_start — najwcześniejszy początek, który tę sumę daje.
    current_sum, current_start = 0, 0
    for index, value in enumerate(numbers):
        # Ujemny dorobek tylko obniżyłby sumę — nowy fragment zaczyna się tutaj.
        # Przy dorobku równym 0 zostaje stary początek, bo jest wcześniejszy.
        if current_sum < 0:
            current_sum, current_start = 0, index
        current_sum += value
        # Tylko „>”: przy remisie zostaje fragment znaleziony wcześniej — ten
        # z najwcześniejszym początkiem, a przy tym samym początku najkrótszy.
        if current_sum > best_sum:
            best_sum, best_start, best_end = current_sum, current_start, index
    return (best_sum, best_start, best_end)
