# Najkrótsza trasa — rozwiązanie wzorcowe (algorytm Dijkstry z kopcem).
# Złożoność: O((V + E) · log V) czasu, O(V + E) pamięci — V miejsc, E dróg.

import heapq


def shortest_path(graph, start, goal):
    """Zwraca (długość, trasa) najkrótszej trasy ze start do goal albo None, gdy jej nie ma."""
    distances = {start: 0}  # najkrótsza znana dotąd długość dojazdu do miejsca
    previous = {}  # skąd przyjechaliśmy do miejsca na najkrótszej znanej trasie
    visited = set()  # miejsca, których odległość jest już ostateczna
    heap = [(0, start)]
    while heap:
        # Najbliższe nieodwiedzone miejsce: każda inna trasa do niego prowadziłaby
        # przez miejsce co najmniej tak odległe, a długości dróg nie są ujemne.
        distance, place = heapq.heappop(heap)
        if place in visited:
            continue  # starszy, gorszy wpis — to miejsce już rozliczyliśmy
        visited.add(place)
        if place == goal:
            # Cofamy się po previous od celu do startu i odwracamy listę.
            path = [goal]
            while path[-1] != start:
                path.append(previous[path[-1]])
            path.reverse()
            return distance, path
        # Miejsce bez dróg wychodzących może nie być kluczem w graph.
        for neighbour, length in graph.get(place, {}).items():
            new_distance = distance + length
            if neighbour not in distances or new_distance < distances[neighbour]:
                distances[neighbour] = new_distance
                previous[neighbour] = place
                heapq.heappush(heap, (new_distance, neighbour))
    return None  # kopiec się opróżnił, a do celu nie dotarliśmy
