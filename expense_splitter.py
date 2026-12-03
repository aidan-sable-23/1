"""Split shared expenses and report who owes whom."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Expense:
    """A single shared expense paid by one person."""

    payer: str
    amount: float
    participants: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("amount must be non-negative")
        if not self.participants:
            raise ValueError("participants must not be empty")
        if self.payer not in self.participants:
            raise ValueError("payer must be one of the participants")


@dataclass(frozen=True)
class Settlement:
    """A transfer from a debtor to a creditor."""

    debtor: str
    creditor: str
    amount: float

    def __str__(self) -> str:
        return f"{self.debtor} owes {self.creditor} ${self.amount:.2f}"


def balances(expenses: Iterable[Expense]) -> dict[str, float]:
    """
    Compute net balance for each person.

    Positive balance means the person should receive money.
    Negative balance means the person owes money.
    """
    nets: dict[str, float] = {}
    for expense in expenses:
        share = expense.amount / len(expense.participants)
        nets[expense.payer] = nets.get(expense.payer, 0.0) + expense.amount
        for person in expense.participants:
            nets[person] = nets.get(person, 0.0) - share
    return {person: round(amount, 2) for person, amount in nets.items()}


def settle(expenses: Iterable[Expense]) -> list[Settlement]:
    """
    Settle a list of shared expenses into minimal transfers.

    Returns settlements of the form ``debtor owes creditor amount``.
    """
    nets = balances(expenses)
    debtors = sorted(
        [(person, -amount) for person, amount in nets.items() if amount < -0.005],
        key=lambda item: item[0],
    )
    creditors = sorted(
        [(person, amount) for person, amount in nets.items() if amount > 0.005],
        key=lambda item: item[0],
    )

    settlements: list[Settlement] = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        debtor, debt = debtors[i]
        creditor, credit = creditors[j]
        transfer = round(min(debt, credit), 2)
        if transfer > 0:
            settlements.append(Settlement(debtor, creditor, transfer))
        debt = round(debt - transfer, 2)
        credit = round(credit - transfer, 2)
        debtors[i] = (debtor, debt)
        creditors[j] = (creditor, credit)
        if debt <= 0.005:
            i += 1
        if credit <= 0.005:
            j += 1
    return settlements
