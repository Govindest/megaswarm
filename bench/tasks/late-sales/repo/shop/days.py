"""Turn sale timestamps into calendar days."""
from datetime import datetime, timedelta, timezone


def local_day(ts, offset_minutes):
    """The shop's calendar day for a unix timestamp. offset_minutes is minutes east of UTC."""
    return datetime.fromtimestamp(ts, timezone.utc).date()


def week_of(day):
    """The seven days, Monday to Sunday, of the week that holds day."""
    monday = day - timedelta(days=day.weekday())
    return [monday + timedelta(days=i) for i in range(7)]
