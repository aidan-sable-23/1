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

### Tests

```bash
pytest
```
