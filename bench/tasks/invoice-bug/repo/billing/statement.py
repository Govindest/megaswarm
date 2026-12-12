from billing.split import split


def statement(total_cents, payers):
    """payers: {name: weight}. Returns lines like 'ana: $1.50'."""
    names = list(payers)
    shares = split(total_cents, [payers[n] for n in names])
    return [f"{n}: ${s // 100}.{s % 100:02d}" for n, s in zip(names, shares)]
