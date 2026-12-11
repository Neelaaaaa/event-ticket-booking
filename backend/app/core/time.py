
from datetime import datetime, timezone


def utc_now() -> datetime:
    """Current time in UTC, without timezone info (this is how we store times in the DB)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def to_utc_naive(value: datetime) -> datetime:
    """Converts any datetime to UTC and drops the timezone info.
    A datetime without timezone info is assumed to already be UTC."""
    if value.tzinfo is not None:
        value = value.astimezone(timezone.utc).replace(tzinfo=None)
    return value
