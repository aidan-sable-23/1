"""Tests for the expense_splitter module."""

import pytest

from expense_splitter import Expense, Settlement, balances, settle


def test_balances_equal_split() -> None:
    expenses = [
        Expense("Alice", 60.0, ("Alice", "Bob", "Carol")),
    ]
    assert balances(expenses) == {
        "Alice": 40.0,
        "Bob": -20.0,
        "Carol": -20.0,
    }


def test_settle_simple_trip() -> None:
    expenses = [
        Expense("Alice", 60.0, ("Alice", "Bob", "Carol")),
        Expense("Bob", 30.0, ("Alice", "Bob", "Carol")),
    ]
    result = settle(expenses)
    assert result == [
        Settlement("Carol", "Alice", 30.0),
    ]


def test_settle_multiple_creditors() -> None:
    expenses = [
        Expense("Alice", 90.0, ("Alice", "Bob", "Carol")),
        Expense("Bob", 30.0, ("Alice", "Bob")),
    ]
    result = settle(expenses)
    total_paid = sum(s.amount for s in result)
    assert total_paid == pytest.approx(45.0)
    assert all(s.amount > 0 for s in result)
    # Carol owes Alice for her share of the first expense only.
    assert any(s.debtor == "Carol" and s.creditor == "Alice" for s in result)


def test_no_expenses_means_no_settlements() -> None:
    assert settle([]) == []
    assert balances([]) == {}


def test_person_pays_only_for_themselves() -> None:
    expenses = [Expense("Alice", 25.0, ("Alice",))]
    assert balances(expenses) == {"Alice": 0.0}
    assert settle(expenses) == []


def test_expense_validation() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        Expense("Alice", -1.0, ("Alice", "Bob"))
    with pytest.raises(ValueError, match="empty"):
        Expense("Alice", 10.0, ())
    with pytest.raises(ValueError, match="payer must be one of the participants"):
        Expense("Alice", 10.0, ("Bob", "Carol"))


def test_settlement_str() -> None:
    assert str(Settlement("Bob", "Alice", 12.5)) == "Bob owes Alice $12.50"
