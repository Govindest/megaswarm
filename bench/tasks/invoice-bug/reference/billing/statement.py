from billing.split import split


def statement(total_cents, payers):
    names = list(payers)
    shares = split(total_cents, [payers[n] for n in names])
    return [f"{n}: {'-' if s < 0 else ''}${abs(s) // 100}.{abs(s) % 100:02d}" for n, s in zip(names, shares)]
