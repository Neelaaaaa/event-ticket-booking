
from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, field_validator

from app.models.event import EventCategory

# Money coming in: not negative, at most 2 decimal places (e.g. 2499.50)
MoneyIn = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]
# Money going out: sent as a normal JSON number instead of a string
MoneyOut = Annotated[Decimal, PlainSerializer(float, return_type=float, when_used="json")]


class EventCreate(BaseModel):
    code: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: EventCategory
    starts_at: datetime
    price: MoneyIn
    seats_available: int = Field(ge=0)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: EventCategory
    starts_at: datetime
    price: MoneyOut
    seats_available: int

    @field_validator("starts_at")
    @classmethod
    def mark_as_utc(cls, value: datetime) -> datetime:
        """The DB stores UTC without a timezone label; add it so the frontend reads it correctly."""
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value

class EventSearchParams(BaseModel):
    """Filters for GET /api/events/search. Every filter is optional."""

    name: str | None = None
    venue: str | None = None
    category: EventCategory | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    min_price: Decimal | None = Field(default=None, ge=0)
    max_price: Decimal | None = Field(default=None, ge=0)

class EventUpdate(BaseModel):
    """Every field is optional: only the fields you send get changed."""

    code: str | None = Field(default=None, min_length=1, max_length=30)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    venue: str | None = Field(default=None, min_length=1, max_length=200)
    category: EventCategory | None = None
    starts_at: datetime | None = None
    price: MoneyIn | None = None
    seats_available: int | None = Field(default=None, ge=0)


class SeatsAdd(BaseModel):
    seats: int = Field(ge=1)
