
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

from app.models.booking import BookingStatus
from app.schemas.event import EventOut, MoneyOut


class BookingCreate(BaseModel):
    # strict=True: only real whole numbers. 2.5, "2" or null are rejected.
    tickets: int = Field(strict=True, ge=1)


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tickets: int
    total_price: MoneyOut
    booked_at: datetime
    status: BookingStatus
    event: EventOut

    @field_validator("booked_at")
    @classmethod
    def mark_as_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value

    @computed_field
    @property
    def can_cancel(self) -> bool:
        """Tells the frontend whether to show the Cancel button."""
        return self.status == BookingStatus.CONFIRMED and self.event.starts_at > datetime.now(timezone.utc)
