# Wydawanie reszty — rozwiązanie wzorcowe (programowanie dynamiczne).
# Złożoność: O(amount · len(coins)) czasu i O(amount) pamięci — w obu funkcjach.


def min_coins(amount, coins):
    """Zwraca najmniejszą liczbę monet, które dają amount, albo None, gdy się nie da."""
    # fewest[x] = najmniejsza liczba monet dająca kwotę x; None — kwoty x nie da się ułożyć.
    fewest = [0] + [None] * amount  # kwota 0 to zero monet
    for value in range(1, amount + 1):
        for coin in coins:
            # Jeśli ostatnia moneta to coin, resztę value - coin trzeba ułożyć wcześniej.
            if coin <= value and fewest[value - coin] is not None:
                candidate = fewest[value - coin] + 1
                if fewest[value] is None or candidate < fewest[value]:
                    fewest[value] = candidate
    return fewest[amount]


def count_change(amount, coins):
    """Zwraca liczbę sposobów ułożenia amount z monet (kolejność monet się nie liczy)."""
    # ways[x] = na ile sposobów da się ułożyć kwotę x z nominałów rozpatrzonych do tej pory.
    ways = [1] + [0] * amount  # kwotę 0 układa się na jeden sposób: bez żadnej monety
    # Nominały w pętli zewnętrznej: każdy sposób składamy „od pierwszego nominału
    # do ostatniego”, więc 1 + 2 i 2 + 1 to ten sam, raz policzony sposób.
    for coin in coins:
        for value in range(coin, amount + 1):
            ways[value] += ways[value - coin]
    return ways[amount]
