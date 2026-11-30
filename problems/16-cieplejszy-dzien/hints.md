## Podpowiedź 1

Idź po dniach od początku i trzymaj listę dni, które **wciąż czekają** na cieplejszy dzień. Kiedy
przychodzi nowy dzień, sprawdź, którym czekającym dniom kończy się czekanie — wszystkim chłodniejszym
od niego. Dla każdego z nich wynik to różnica indeksów.

## Podpowiedź 2

Czekające dni trzymaj na **stosie**, czyli zwykłej liście, na którą odkładasz na koniec (`append`)
i z której zdejmujesz z końca (`pop`). Temperatury na stosie od dołu do góry nigdy nie rosną: gdyby
wyżej leżał dzień cieplejszy, ten niżej doczekałby się już wcześniej. Dlatego wystarczy patrzeć
na wierzch: dopóki dzień z wierzchu jest chłodniejszy od dzisiejszego, zdejmij go i zapisz wynik.
Potem połóż dzisiejszy dzień na stos. Dni, które zostaną na stosie do końca, mają wynik 0.

Dla `[12, 14, 13, 11, 15]`:

```text
dzień  temp.  zdjęte ze stosu (wynik)        stos po kroku
0      12     -                              [0]
1      14     dzień 0 (1)                    [1]
2      13     -                              [1, 2]
3      11     -                              [1, 2, 3]
4      15     dni 3 (1), 2 (2) i 1 (3)       [4]
```

## Podpowiedź 3

```python
result = [0] * len(temperatures)
waiting = []                    # stos indeksów czekających dni
for today, temperature in enumerate(temperatures):
    while waiting and temperatures[waiting[-1]] < temperature:
        day = waiting.pop()
        result[day] = ...
    ...                         # dzisiaj też zaczyna czekać
return result
```
