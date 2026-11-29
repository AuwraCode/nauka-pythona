# Rozwiązanie wzorcowe — pętle for i while.


def sum_of_digits(n):
    """Zwraca sumę cyfr liczby całkowitej."""
    if not isinstance(n, int):
        raise TypeError(f"n musi być typu int, a jest typu {type(n).__name__}")
    n = abs(n)
    total = 0
    while n > 0:
        total += n % 10  # ostatnia cyfra
        n //= 10  # obcięcie ostatniej cyfry
    return total


def fizzbuzz(n):
    """Zwraca listę napisów FizzBuzz dla liczb od 1 do n."""
    if not isinstance(n, int):
        raise TypeError(f"n musi być typu int, a jest typu {type(n).__name__}")
    if n < 0:
        raise ValueError("n nie może być ujemne")
    result = []
    for i in range(1, n + 1):
        if i % 15 == 0:  # przed 3 i 5, bo 15 dzieli się przez obie
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result


def collatz_steps(n):
    """Zwraca liczbę kroków Collatza potrzebnych, żeby dojść do 1."""
    if not isinstance(n, int):
        raise TypeError(f"n musi być typu int, a jest typu {type(n).__name__}")
    if n < 1:
        raise ValueError("n musi być dodatnie")  # dla 0 pętla nigdy by się nie skończyła
    steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    return steps


def longest_streak(items):
    """Zwraca długość najdłuższej serii sąsiadujących równych elementów."""
    best = 0
    current = 0
    for index, item in enumerate(items):  # dla None Python sam zgłosi TypeError
        if index > 0 and item == items[index - 1]:
            current += 1
        else:
            current = 1
        best = max(best, current)  # w każdym obrocie — także dla serii na końcu
    return best
