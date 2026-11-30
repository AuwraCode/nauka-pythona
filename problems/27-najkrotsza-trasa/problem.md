# Najkrótsza trasa

Aplikacja do nawigacji rowerowej zna mapę okolicy: miejsca i jednokierunkowe drogi między nimi
wraz z ich długością w kilometrach. Mapa to słownik `graph`, w którym kluczem jest miejsce,
a wartością słownik `{sąsiad: długość}` z drogami wychodzącymi z tego miejsca. Miejsce, z którego
nie wychodzi żadna droga, może nie być kluczem — występuje wtedy tylko jako sąsiad. Napisz funkcję
`shortest_path(graph, start, goal)`, która zwraca krotkę `(distance, path)`: długość najkrótszej
trasy ze `start` do `goal` i listę miejsc na tej trasie, od `start` do `goal` włącznie.

Gdy do `goal` nie da się dojechać, zwróć `None`. Gdy `start == goal`, trasa składa się z jednego
miejsca: `(0, [start])`. W testach najkrótsza trasa jest zawsze dokładnie jedna, więc nie trzeba
rozstrzygać remisów.

Przyda się kopiec z modułu `heapq` z biblioteki standardowej (`import heapq`). Kopiec to zwykła
lista, do której `heapq.heappush(heap, item)` dokłada element, a `heapq.heappop(heap)` zdejmuje
z niej i zwraca element najmniejszy — oba w czasie O(log n). Elementami mogą być krotki
`(odległość, miejsce)`: porównują się pole po polu, więc pierwsze zejdzie z kopca miejsce
o najmniejszej odległości.

## Przykłady

```python
city = {
    "dom": {"park": 4, "sklep": 1},
    "sklep": {"park": 2, "szkoła": 6},
    "park": {"szkoła": 1},
    "szkoła": {"kino": 3},
}
shortest_path(city, "dom", "szkoła")
# → (4, ['dom', 'sklep', 'park', 'szkoła'])
# (1 + 2 + 1 — krócej niż prosto przez park: 4 + 1)
shortest_path(city, "dom", "kino")
# → (7, ['dom', 'sklep', 'park', 'szkoła', 'kino'])
shortest_path(city, "kino", "dom")    # → None  (jednokierunkowe drogi)
shortest_path(city, "park", "park")   # → (0, ['park'])
```

## Ograniczenia

- Do 1000 miejsc i 10 000 dróg. Nazwy miejsc to napisy, długości dróg — liczby całkowite od 0
  do 1000. Dane są zawsze poprawne, nie trzeba ich sprawdzać.
- `start` i `goal` występują w grafie — jako klucz albo jako sąsiad.
- Drogi mogą tworzyć cykle, a między dwoma miejscami mogą biec drogi w obie strony.
- Oczekiwana złożoność: O((V + E) · log V), gdzie V to liczba miejsc, a E — liczba dróg.
