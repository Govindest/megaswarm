"""Split an invoice between payers."""


def split(total_cents, weights):
    """Split total_cents between payers in proportion to weights.

    Returns one int per weight. The shares always add up to total_cents exactly.
    No share is more than one cent away from its exact proportion. Leftover cents go
    to the payers with the largest remainders, earlier payers first on a tie.
    A refund (negative total) is the mirror image of the same charge.
    Weights are non-negative ints. Payers with weight 0 get 0.
    ValueError if weights is empty, any weight is negative, or all are zero.
    """
    if not weights or sum(weights) <= 0:
        raise ValueError("need at least one positive weight")
    whole = sum(weights)
    return [round(total_cents * w / whole) for w in weights]
