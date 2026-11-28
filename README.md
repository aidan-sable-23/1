# Expense Splitter

A small Python module that splits shared expenses between people and returns who owes whom and how much.

## Install

```bash
pip install -r requirements.txt
```

## Usage

```python
from expense_splitter import Expense, settle

expenses = [
    Expense(payer="Alice", amount=60, participants=["Alice", "Bob", "Carol"]),
    Expense(payer="Bob", amount=30, participants=["Alice", "Bob"]),
]

for payment in settle(expenses):
    print(payment)
# Carol owes Alice $20.00
# Bob owes Alice $5.00
```

Each `Expense` records who paid, how much, and who shared the cost. Call `settle(...)` to get a list of `Settlement` objects (`debtor`, `creditor`, `amount`) that clear everyone's balances with as few transfers as practical.

## API

- `Expense(payer, amount, participants=None)` — one shared bill. If `participants` is omitted, only the payer is responsible.
- `balances(expenses)` — net balance per person (positive = owed money, negative = owes money).
- `settle(expenses, starting_balances=None)` — minimal settle-up transfers.

Amounts use `decimal.Decimal` with cent precision so shares always sum back to the original total.

## Tests

```bash
pytest
```
