from datetime import datetime, timedelta, timezone


def local_day(ts, offset_minutes):
    return datetime.fromtimestamp(ts, timezone(timedelta(minutes=offset_minutes))).date()


def week_of(day):
    monday = day - timedelta(days=day.weekday())
    return [monday + timedelta(days=i) for i in range(7)]
