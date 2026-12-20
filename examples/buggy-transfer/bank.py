"""A money transfer, with a bug and without it. The balances are a list of integers."""


def _check(balances, source, target, amount):
    if not (0 <= source < len(balances) and 0 <= target < len(balances)):
        raise IndexError("no such account")
    if not 0 <= amount <= balances[source]:
        raise ValueError("bad amount")


def transfer_buggy(balances, source, target, amount):
    _check(balances, source, target, amount)
    source_balance = balances[source]
    target_balance = balances[target]  # read before the first write
    balances[source] = source_balance - amount
    balances[target] = target_balance + amount


def transfer(balances, source, target, amount):
    _check(balances, source, target, amount)
    balances[source] -= amount
    balances[target] += amount  # read after the first write
