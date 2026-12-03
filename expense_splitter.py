"""Split shared expenses and report who owes whom."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence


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


def equal_shares(amount: float, participants: Sequence[str]) -> dict[str, float]:
    """
    Split ``amount`` equally among ``participants`` in whole cents.

    Rounding rule: convert the amount to integer cents (half-up), give each
    person ``total_cents // n``, then assign leftover cents one at a time to
    participants in the order they appear. The first leftover cent goes to the
    first participant, the second leftover cent to the second participant, and
    so on. Shares always sum exactly to the rounded total.
    """
    if amount < 0:
        raise ValueError("amount must be non-negative")
    if not participants:
        raise ValueError("participants must not be empty")

    total_cents = int(amount * 100 + 0.5)
    n = len(participants)
    base, leftover = divmod(total_cents, n)
    shares: dict[str, float] = {}
    for index, person in enumerate(participants):
        cents = base + (1 if index < leftover else 0)
        shares[person] = round(cents / 100.0, 2)
    return shares


def balances(expenses: Iterable[Expense]) -> dict[str, float]:
    """
    Compute net balance for each person.

    Positive balance means the person should receive money.
    Negative balance means the person owes money.
    Shares use :func:`equal_shares` so uneven cent remainders are assigned
    in participant order.
    """
    nets: dict[str, float] = {}
    for expense in expenses:
        shares = equal_shares(expense.amount, expense.participants)
        nets[expense.payer] = nets.get(expense.payer, 0.0) + expense.amount
        for person, share in shares.items():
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
