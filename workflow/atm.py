"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        """Link the next handler and return it (so that a.set_next(b).set_next(c) works)."""
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Return {denomination: notes} for ``amount`` without touching the counts.

        Take what you can from this tray and pass the rest to ``self.next``.
        Raise CannotDispenseError if the chain cannot make the amount.
        TODO: implement. Then make test_greedy_is_not_enough pass (see the README).
        """
        if amount < 0:
            raise CannotDispenseError(f"cannot dispense {amount}")
        if amount == 0:
            return {}
        max_notes = min(self.count, amount // self.denomination)
        for n in range(max_notes, -1, -1):
            remainder = amount - n * self.denomination
            try:
                rest = self.next.plan(remainder) if self.next else ({} if remainder == 0 else None)
            except CannotDispenseError:
                continue
            if rest is not None:
                result = dict(rest)
                if n:
                    result[self.denomination] = n
                return result
        raise CannotDispenseError(f"cannot dispense {amount}")


class ATM:
    """Builds the chain of trays, largest denomination first.

    TODO: implement. withdraw() is all or nothing: on any error no note leaves the ATM.
    """

    def __init__(self, cash: dict[int, int]):
        self._trays = {denomination: Tray(denomination, count)
                       for denomination, count in sorted(cash.items(), reverse=True)}
        trays = list(self._trays.values())
        for current, following in zip(trays, trays[1:]):
            current.set_next(following)
        self._head = trays[0] if trays else None

    @property
    def balance(self) -> int:
        return sum(d * tray.count for d, tray in self._trays.items())

    def notes(self) -> dict[int, int]:
        return {d: tray.count for d, tray in self._trays.items()}

    def withdraw(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if self.balance < amount:
            raise InsufficientFundsError(f"ATM holds {self.balance}, requested {amount}")
        plan = self._head.plan(amount) if self._head else None
        if plan is None:
            raise CannotDispenseError(f"cannot dispense {amount}")
        for denomination, count in plan.items():
            self._trays[denomination].count -= count
        return plan
