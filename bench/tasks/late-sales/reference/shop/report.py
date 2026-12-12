from shop.days import local_day, week_of


def weekly(sales, day, offset_minutes=0):
    """Lines like 'Mon 2026-06-01: 12.50' for the week that holds day, one per day, zeros included.

    sales: list of (unix timestamp, cents).
    """
    days = week_of(day)
    totals = dict.fromkeys(days, 0)
    for ts, cents in sales:
        d = local_day(ts, offset_minutes)
        if days[0] <= d <= days[-1]:
            totals[d] += cents
    return [f"{d:%a %Y-%m-%d}: {c // 100}.{c % 100:02d}" for d, c in totals.items()]


def week_total(sales, day, offset_minutes=0):
    """Cents sold in the week that holds day."""
    start, end = week_of(day)[0], week_of(day)[-1]
    return sum(c for ts, c in sales if start <= local_day(ts, offset_minutes) <= end)
