def split(total_cents, weights):
    if not weights or min(weights) < 0 or not sum(weights):
        raise ValueError("need non-negative weights and at least one positive")
    sign, total, whole = (-1 if total_cents < 0 else 1), abs(total_cents), sum(weights)
    shares = [total * w // whole for w in weights]
    order = sorted(range(len(weights)), key=lambda i: -(total * weights[i] % whole))
    for i in order[: total - sum(shares)]:
        shares[i] += 1
    return [sign * s for s in shares]
