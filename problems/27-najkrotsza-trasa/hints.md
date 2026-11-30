## Podpowiedź 1

To zadanie rozwiązuje algorytm Dijkstry. Trzymaj w słowniku `distances` najkrótszą znaną dotąd
odległość do każdego miejsca (na początku `{start: 0}`). W każdym kroku bierz nieodwiedzone
miejsce o najmniejszej znanej odległości — ta odległość jest już ostateczna, bo długości dróg nie
są ujemne, a każda inna trasa wiodłaby przez miejsce co najmniej tak odległe. Potem sprawdź jego
sąsiadów: jeśli przez to miejsce dojedziesz do sąsiada krócej niż dotąd, popraw jego odległość.

## Podpowiedź 2

Najbliższe miejsce wybieraj z kopca krotek `(odległość, miejsce)`. To samo miejsce może trafić
na kopiec kilka razy, z coraz lepszą odległością — gdy zejdzie z niego po raz drugi, pomiń je
(pomoże zbiór `visited`). Żeby odtworzyć trasę, przy każdej poprawie odległości zapisz w słowniku
`previous`, skąd się przyjechało; na końcu idź od `goal` po `previous` aż do `start` i odwróć
listę. Sąsiadów czytaj przez `graph.get(place, {})`, bo nie każde miejsce jest kluczem.

## Podpowiedź 3

```python
distances = {start: 0}
previous = {}
visited = set()
heap = [(0, start)]
while heap:
    distance, place = heapq.heappop(heap)
    if place in visited:
        continue
    visited.add(place)
    if place == goal:
        ...  # odtwórz trasę z previous i zwróć (distance, path)
    for neighbour, length in graph.get(place, {}).items():
        new_distance = distance + length
        if ...:  # sąsiad jeszcze nieznany albo nowa trasa krótsza
            distances[neighbour] = new_distance
            previous[neighbour] = place
            heapq.heappush(heap, (new_distance, neighbour))
return None
```
