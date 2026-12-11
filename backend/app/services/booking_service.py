
from app.core.exceptions import BadRequestError, NotFoundError, PermissionDeniedError
from app.core.time import utc_now
from app.models.booking import Booking, BookingStatus
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository


class BookingService:
    def __init__(self, bookings: BookingRepository, events: EventRepository):
        self.bookings = bookings
        self.events = events

    def book(self, user: User, event_id: int, tickets: int) -> Booking:
        event = self.events.get(event_id)
        if event is None:
            raise NotFoundError("Event not found")
        if event.starts_at <= utc_now():
            raise BadRequestError("Cannot book an event that has already started")

        # The atomic update is the real guard: it fails if there aren't enough seats,
        # even when another booking happens at the same moment.
        if not self.events.try_reserve_seats(event.id, tickets):
            raise BadRequestError("Not enough seats available")

        booking = Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=tickets,
            total_price=event.price * tickets,  # price snapshot at booking time
            booked_at=utc_now(),
            status=BookingStatus.CONFIRMED,
        )
        return self.bookings.add(booking)

    def list_for_user(self, user: User) -> list[Booking]:
        return self.bookings.list_for_user(user.id)

    def cancel(self, user: User, booking_id: int) -> Booking:
        booking = self.bookings.get(booking_id)
        if booking is None:
            raise NotFoundError("Booking not found")
        if booking.user_id != user.id:
            raise PermissionDeniedError("You can only cancel your own bookings")
        if booking.status == BookingStatus.CANCELLED:
            raise BadRequestError("Booking is already cancelled")
        if booking.event.starts_at <= utc_now():
            raise BadRequestError("Cannot cancel a booking after the event has started")

        # Atomic flip: protects against two cancel requests arriving together
        if not self.bookings.mark_cancelled(booking.id):
            raise BadRequestError("Booking is already cancelled")
        self.events.release_seats(booking.event_id, booking.tickets)
        return self.bookings.save(booking)  # one commit for both changes
