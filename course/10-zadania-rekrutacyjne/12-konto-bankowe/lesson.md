# Konto bankowe

Klasyczne zadanie z programowania obiektowego: konto, które pilnuje własnych zasad — saldo nie spada
poniżej zera, a każda zmiana salda zostaje w historii. Kwoty trzymamy w **groszach** jako `int`:
`float` nie zapisze dokładnie nawet `0.1`, a w pieniądzach liczy się każdy grosz.

## Zadanie

Uzupełnij wyjątek **`InsufficientFundsError`** — ma dziedziczyć po `ValueError` — i napisz klasę
**`BankAccount`**:

- **`BankAccount(owner, balance=0)`** — konto właściciela `owner` z saldem początkowym `balance`
  (w groszach). Atrybut `owner` zwraca właściciela.
- **`balance`** — bieżące saldo, tylko do odczytu: `account.balance = 100` zgłasza `AttributeError`.
- **`deposit(amount)`** — wpłata.
- **`withdraw(amount)`** — wypłata. Gdy na koncie jest mniej niż `amount`, zgłoś
  `InsufficientFundsError`, a saldo zostaw bez zmian.
- **`transfer(target, amount)`** — przelew na konto `target`: z tego konta schodzi `amount`,
  a na `target` wpływa tyle samo. Przy braku środków — `InsufficientFundsError` i oba konta bez zmian.
- **`history()`** — lista wykonanych operacji jako krotki `(rodzaj, kwota, saldo_po_operacji)`,
  od najstarszej. Rodzaje: `"deposit"`, `"withdraw"`, `"transfer_out"` (na koncie nadawcy)
  i `"transfer_in"` (na koncie odbiorcy). Saldo początkowe nie jest operacją, a nieudane operacje
  nie trafiają do historii. Zmiana zwróconej listy nie zmienia historii konta.

```python
account = BankAccount("Anna", 10_000)  # 100,00 zł
account.deposit(5_000)
account.withdraw(2_000)
account.balance           # 13000
account.history()
# [("deposit", 5000, 15000), ("withdraw", 2000, 13000)]
account.withdraw(20_000)  # InsufficientFundsError — saldo nadal 13000

savings = BankAccount("Anna")
account.transfer(savings, 3_000)
account.balance           # 10000
savings.balance           # 3000
savings.history()         # [("transfer_in", 3000, 3000)]
```

Walidacja:

- `owner` nie jest napisem → `TypeError`; pusty albo złożony z samych spacji → `ValueError`;
- `balance` nie jest liczbą całkowitą → `TypeError`; ujemne → `ValueError`;
- `amount` (w `deposit`, `withdraw` i `transfer`) nie jest liczbą całkowitą → `TypeError`;
  zero albo mniej → `ValueError`;
- `target` nie jest kontem `BankAccount` → `TypeError`; przelew na to samo konto → `ValueError`.

`True` i `False` nie są tu liczbami całkowitymi (→ `TypeError`).
