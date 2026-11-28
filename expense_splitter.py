"""Split shared expenses and compute minimal settle-up transfers."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable, Mapping, Sequence


Money = Decimal


def _as_money(value: Money | int | float | str) -> Money:
    """Convert a numeric value to Decimal money with cent precision."""
    if isinstance(value, Decimal):
        money = value
    else:
        money = Decimal(str(value))
    return money.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _split_amount(amount: Money, count: int) -> list[Money]:
    """Split ``amount`` into ``count`` cent-precise shares that sum exactly."""
    if count <= 0:
        raise ValueError("count must be positive")
    total_cents = int((amount * 100).to_integral_value(rounding=ROUND_HALF_UP))
    base, leftover = divmod(total_cents, count)
    return [
        (Decimal(base + (1 if index < leftover else 0)) / Decimal(100))
        for index in range(count)
    ]


@dataclass(frozen=True, slots=True)
class Expense:
    """One shared expense paid by a single person.

    Args:
        payer: Who paid the bill.
        amount: Total amount paid.
        participants: People who should share the cost. Defaults to ``[payer]``
            when omitted. Each participant pays an equal share of ``amount``.
    """

    payer: str
    amount: Money | int | float | str
    participants: Sequence[str] | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "amount", _as_money(self.amount))
        names = list(self.participants) if self.participants is not None else [self.payer]
        if not self.payer.strip():
            raise ValueError("payer must be a non-empty name")
        if not names:
            raise ValueError("participants must not be empty")
        if any(not name.strip() for name in names):
            raise ValueError("participant names must be non-empty")
        if self.amount < 0:
            raise ValueError("amount must be non-negative")
        object.__setattr__(self, "participants", tuple(names))


@dataclass(frozen=True, slots=True)
class Settlement:
    """A transfer from one person to another to settle balances."""

    debtor: str
    creditor: str
    amount: Money

    def __str__(self) -> str:
        return f"{self.debtor} owes {self.creditor} ${self.amount}"


def balances(expenses: Iterable[Expense]) -> dict[str, Money]:
    """Return each person's net balance.

    Positive balance means others owe them money; negative means they owe.
    """
    paid: dict[str, Money] = defaultdict(lambda: Decimal("0.00"))
    owed: dict[str, Money] = defaultdict(lambda: Decimal("0.00"))

    for expense in expenses:
        paid[expense.payer] += expense.amount
        shares = _split_amount(expense.amount, len(expense.participants))
        for person, share in zip(expense.participants, shares, strict=True):
            owed[person] += share

    people = set(paid) | set(owed)
    return {
        person: (paid[person] - owed[person]).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        for person in sorted(people)
    }


def settle(
    expenses: Iterable[Expense],
    *,
    starting_balances: Mapping[str, Money | int | float | str] | None = None,
) -> list[Settlement]:
    """Compute who owes whom after sharing ``expenses``.

    Uses a greedy settle-up: largest debtors pay largest creditors until
    balances clear. Returns an empty list when nobody owes anything.
    """
    net = balances(expenses)
    if starting_balances:
        for person, value in starting_balances.items():
            current = net.get(person, Decimal("0.00")) + _as_money(value)
            net[person] = current.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    debtors = sorted(
        ((person, -balance) for person, balance in net.items() if balance < 0),
        key=lambda item: item[1],
        reverse=True,
    )
    creditors = sorted(
        ((person, balance) for person, balance in net.items() if balance > 0),
        key=lambda item: item[1],
        reverse=True,
    )

    settlements: list[Settlement] = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        debtor, debt = debtors[i]
        creditor, credit = creditors[j]
        transfer = min(debt, credit).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if transfer > 0:
            settlements.append(Settlement(debtor=debtor, creditor=creditor, amount=transfer))

        debt -= transfer
        credit -= transfer
        if debt == 0:
            i += 1
        else:
            debtors[i] = (debtor, debt)
        if credit == 0:
            j += 1
        else:
            creditors[j] = (creditor, credit)

    return settlements
