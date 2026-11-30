# Głos większości — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu i O(k) pamięci, gdzie k to liczba różnych głosów.


def majority(votes):
    """Zwraca głos, który ma ponad połowę wszystkich głosów, albo None."""
    counts = {}  # głos -> ile razy padł do tej pory
    for vote in votes:
        counts[vote] = counts.get(vote, 0) + 1
        # „Ponad połowa” bez ułamków: 2 * count > len(votes). Dokładnie połowa nie wystarcza.
        # Ponad połowę może mieć tylko jeden głos, a liczniki rosną — można kończyć od razu.
        if 2 * counts[vote] > len(votes):
            return vote
    return None  # pusta lista albo nikt nie przekroczył połowy
