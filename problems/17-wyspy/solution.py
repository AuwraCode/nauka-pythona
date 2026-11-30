# Wyspy na mapie — rozwiązanie wzorcowe (przeszukiwanie wszerz, BFS).
# Złożoność: O(w · k) czasu i pamięci dla mapy o w wierszach i k kolumnach.

from collections import deque

# Sąsiedzi pola: wyżej, niżej, w lewo, w prawo (po skosie się nie liczy).
STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def island_sizes(grid):
    """Zwraca listę wielkości wszystkich wysp (w kolejności czytania mapy)."""
    rows = len(grid)
    cols = len(grid[0]) if grid else 0
    visited = set()  # pola lądu przypisane już do jakiejś wyspy
    sizes = []
    for row in range(rows):
        for col in range(cols):
            if grid[row][col] != "#" or (row, col) in visited:
                continue
            # Nowa wyspa: BFS od tego pola odwiedza cały jej ląd, warstwa po warstwie.
            visited.add((row, col))
            queue = deque([(row, col)])
            size = 0
            while queue:
                r, c = queue.popleft()
                size += 1
                for dr, dc in STEPS:
                    nr, nc = r + dr, c + dc
                    # Sąsiad musi leżeć na mapie, być lądem i nie być jeszcze odwiedzony.
                    inside = 0 <= nr < rows and 0 <= nc < cols
                    if inside and grid[nr][nc] == "#" and (nr, nc) not in visited:
                        visited.add((nr, nc))  # od razu, żeby nie trafił do kolejki dwa razy
                        queue.append((nr, nc))
            sizes.append(size)
    return sizes


def count_islands(grid):
    """Zwraca liczbę wysp na mapie."""
    return len(island_sizes(grid))


def largest_island(grid):
    """Zwraca liczbę pól największej wyspy (0, gdy na mapie nie ma lądu)."""
    sizes = island_sizes(grid)
    return max(sizes) if sizes else 0
