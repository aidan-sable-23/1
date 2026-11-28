"""Tests for expense_splitter."""

from decimal import Decimal

import pytest

from expense_splitter import Expense, Settlement, balances, settle


def test_simple_three_way_split():
    expenses = [
        Expense(payer="Alice", amount=60, participants=["Alice", "Bob", "Carol"]),
    ]
    result = settle(expenses)
    assert result == [
        Settlement(debtor="Bob", creditor="Alice", amount=Decimal("20.00")),
        Settlement(debtor="Carol", creditor="Alice", amount=Decimal("20.00")),
    ]


def test_multiple_expenses_settle_net():
    expenses = [
        Expense(payer="Alice", amount=90, participants=["Alice", "Bob", "Carol"]),
        Expense(payer="Bob", amount=30, participants=["Alice", "Bob", "Carol"]),
    ]
    # Alice paid 90, Bob paid 30, Carol paid 0; fair share = 40 each.
    # Alice +50, Bob -10, Carol -40 → Carol owes Alice 40, Bob owes Alice 10.
    result = settle(expenses)
    by_pair = {(s.debtor, s.creditor): s.amount for s in result}
    assert by_pair[("Carol", "Alice")] == Decimal("40.00")
    assert by_pair[("Bob", "Alice")] == Decimal("10.00")
    assert sum(s.amount for s in result) == Decimal("50.00")


def test_already_settled_returns_empty():
    expenses = [
        Expense(payer="Alice", amount=20, participants=["Alice", "Bob"]),
        Expense(payer="Bob", amount=20, participants=["Alice", "Bob"]),
    ]
    assert settle(expenses) == []


def test_payer_only_expense_has_zero_effect_on_others():
    expenses = [Expense(payer="Alice", amount=15)]
    assert balances(expenses) == {"Alice": Decimal("0.00")}
    assert settle(expenses) == []


def test_uneven_participation():
    expenses = [
        Expense(payer="Dana", amount=40, participants=["Dana", "Eve"]),
        Expense(payer="Eve", amount=10, participants=["Dana", "Eve", "Frank"]),
    ]
    result = settle(expenses)
    assert result
    # Net transfers should clear all balances.
    net = balances(expenses)
    for settlement in result:
        net[settlement.debtor] += settlement.amount
        net[settlement.creditor] -= settlement.amount
    assert all(value == Decimal("0.00") for value in net.values())


def test_amount_that_does_not_divide_evenly():
    expenses = [
        Expense(payer="Alice", amount="10.00", participants=["Alice", "Bob", "Carol"]),
    ]
    # 10.00 / 3 → 3.34, 3.33, 3.33 (cents distributed so shares sum to 10.00)
    net = balances(expenses)
    assert sum(net.values()) == Decimal("0.00")
    result = settle(expenses)
    assert sum(s.amount for s in result) == Decimal("6.66") or sum(s.amount for s in result) == Decimal(
        "6.67"
    )
    for settlement in result:
        net[settlement.debtor] += settlement.amount
        net[settlement.creditor] -= settlement.amount
    assert all(value == Decimal("0.00") for value in net.values())


def test_settlement_str():
    settlement = Settlement(debtor="Bob", creditor="Alice", amount=Decimal("12.50"))
    assert str(settlement) == "Bob owes Alice $12.50"


def test_invalid_expense_rejected():
    with pytest.raises(ValueError):
        Expense(payer="", amount=10, participants=["Alice"])
    with pytest.raises(ValueError):
        Expense(payer="Alice", amount=-1, participants=["Alice"])
    with pytest.raises(ValueError):
        Expense(payer="Alice", amount=10, participants=[])


def test_starting_balances_included():
    expenses = [
        Expense(payer="Alice", amount=30, participants=["Alice", "Bob"]),
    ]
    # Without starting balances Bob owes Alice 15.
    # With Bob already owed 5, Bob still owes 10.
    result = settle(expenses, starting_balances={"Bob": 5})
    assert result == [
        Settlement(debtor="Bob", creditor="Alice", amount=Decimal("10.00")),
    ]
