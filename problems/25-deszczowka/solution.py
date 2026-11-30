# Deszczówka — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu, O(1) dodatkowej pamięci.


def trapped_water(heights):
    """Zwraca liczbę jednostek wody, która zostaje między kolumnami o wysokościach heights."""
    # Nad kolumną woda sięga do min(najwyższa po lewej, najwyższa po prawej).
    # Wyższa z dwóch kolumn pod wskaźnikami jest co najmniej tak wysoka jak wszystko,
    # co wskaźniki już minęły. Przy niższej kolumnie poziom wody wyznacza więc samo
    # maksimum z jej strony — liczymy wodę nad nią i przesuwamy ten wskaźnik do środka.
    left, right = 0, len(heights) - 1
    left_max = right_max = 0  # najwyższe kolumny minięte z lewej i z prawej
    water = 0
    while left < right:
        if heights[left] < heights[right]:
            left_max = max(left_max, heights[left])
            water += left_max - heights[left]  # 0, gdy kolumna sama jest nowym maksimum
            left += 1
        else:
            right_max = max(right_max, heights[right])
            water += right_max - heights[right]
            right -= 1
    return water
