# Największy prostokąt — rozwiązanie wzorcowe (stos monotoniczny).
# Złożoność: O(n) czasu i pamięci — każda kamienica raz trafia na stos i raz z niego schodzi.


def largest_rectangle(heights):
    """Zwraca największe pole prostokąta mieszczącego się na kolumnach o wysokościach heights."""
    # Na stosie leżą pary (start, height) o wysokościach rosnących od dołu do góry;
    # start to najdalszy indeks w lewo, od którego wszystkie kamienice mają co najmniej height.
    stack = []
    best = 0
    # Dopisana kamienica o wysokości 0 zdejmie na końcu ze stosu wszystko, co zostało.
    # heights + [0] to nowa lista — wejście się nie zmienia.
    for i, height in enumerate(heights + [0]):
        start = i
        # Niższa kamienica kończy baner każdej wyższej (albo równej) pary ze stosu.
        while stack and stack[-1][1] >= height:
            index, top = stack.pop()
            best = max(best, top * (i - index))  # baner o wysokości top na index..i-1
            start = index  # nowa kamienica sięga w lewo aż do początku zdjętej pary
        stack.append((start, height))
    return best
