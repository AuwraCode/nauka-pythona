# Dekodowanie wiadomości — rozwiązanie wzorcowe (programowanie dynamiczne).
# Złożoność: O(n) czasu i pamięci (wystarczyłyby też dwie zmienne zamiast listy).


def count_decodings(digits):
    """Zwraca, na ile sposobów da się odczytać napis z cyfr (A = 1, B = 2, …, Z = 26)."""
    n = len(digits)
    # ways[i] = na ile sposobów da się odczytać pierwsze i cyfr.
    ways = [0] * (n + 1)
    ways[0] = 1  # pusty początek odczytujemy na jeden sposób
    for i in range(1, n + 1):
        # Ostatnia litera jednocyfrowa: cyfra digits[i - 1] od 1 do 9.
        if digits[i - 1] != "0":
            ways[i] += ways[i - 1]
        # Ostatnia litera dwucyfrowa: digits[i - 2:i] od 10 do 26 ("05" to 5, więc odpada).
        if i >= 2 and 10 <= int(digits[i - 2:i]) <= 26:
            ways[i] += ways[i - 2]
    return ways[n]
