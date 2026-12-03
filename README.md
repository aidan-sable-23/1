# 1

## Expense splitter

A small Python module that splits a list of shared expenses and reports who owes whom.

### Install

```bash
pip install -r requirements.txt
```

### Usage

```python
from expense_splitter import Expense, settle

expenses = [
    Expense("Alice", 60.0, ("Alice", "Bob", "Carol")),  # dinner
    Expense("Bob", 30.0, ("Alice", "Bob", "Carol")),    # taxi
]

for settlement in settle(expenses):
    print(settlement)
# Carol owes Alice $30.00
```

Each `Expense` records who paid, how much, and who shared the cost equally. `settle()` returns the minimal set of transfers that balance everyone out.

### Rounding uneven amounts

Splits are computed in whole cents so shares always add up to the expense total:

1. Convert the amount to integer cents (half-up).
2. Give every participant `total_cents // n`.
3. Assign any leftover cents one at a time, in participant order — the first leftover cent goes to the first participant, the second to the second, and so on.

Example: `$10.00` split among Alice, Bob, and Carol → Alice `$3.34`, Bob `$3.33`, Carol `$3.33`.

```python
from expense_splitter import equal_shares

equal_shares(10.0, ("Alice", "Bob", "Carol"))
# {'Alice': 3.34, 'Bob': 3.33, 'Carol': 3.33}
```

### Tests

```bash
pytest
```
