# Kolejność budowania — rozwiązanie wzorcowe (sortowanie topologiczne).
# Złożoność: O(V² + E) dla V modułów i E zależności — min() przegląda gotowe moduły w każdym kroku.

from collections import defaultdict


def build_order(dependencies):
    """Zwraca kolejność budowania modułów albo None, gdy zależności tworzą cykl."""
    modules = set()  # wszystkie moduły — także te, które występują tylko jako zależności
    missing = defaultdict(int)  # moduł -> ile jego zależności nie jest jeszcze zbudowanych
    needed_by = defaultdict(list)  # zależność -> moduły, które na nią czekają
    for module, needs in dependencies.items():
        modules.add(module)
        for need in needs:
            modules.add(need)
            missing[module] += 1
            needed_by[need].append(module)
    ready = {module for module in modules if missing[module] == 0}
    order = []
    while ready:
        module = min(ready)  # spośród gotowych — alfabetycznie pierwszy
        ready.remove(module)
        order.append(module)
        # Zbudowany moduł odhaczamy u wszystkich, którzy na niego czekali.
        for waiting in needed_by[module]:
            missing[waiting] -= 1
            if missing[waiting] == 0:
                ready.add(waiting)
    # Moduły, które nigdy nie stały się gotowe, czekają na siebie nawzajem — to cykl.
    return order if len(order) == len(modules) else None
