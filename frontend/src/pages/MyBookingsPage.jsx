
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { bookingsApi } from "../api/bookings";
import Toast from "../components/Toast";
import { Message } from "../components/ui";
import { getErrorMessage } from "../utils/errors";
import { formatDate, formatPrice, formatTime } from "../utils/format";

function StatusBadge({ status }) {
  const styles = status === "confirmed" ? "bg-emerald-100 text-emerald-800" : "bg-stone-200 text-stone-600";
  return <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${styles}`}>{status}</span>;
}

function BookingStub({ booking, onCancel }) {
  const { event } = booking;
  const isCancelled = booking.status === "cancelled";

  return (
    <article className={`flex overflow-hidden rounded-xl bg-paper text-ink shadow-lg shadow-black/40 ${isCancelled ? "opacity-60" : ""}`}>
      <div className="flex-1 p-5">
        <div className="flex items-center gap-2">
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-gold-dark">{event.category}</p>
          <StatusBadge status={booking.status} />
        </div>
        <h3 className="mt-1 font-display text-xl font-bold">{event.name}</h3>
        <p className="mt-1 text-sm text-stone-600">
          {event.venue} · {formatDate(event.starts_at)} · {formatTime(event.starts_at)}
        </p>
        <p className="mt-3 text-xs text-stone-500">
          Booking #{booking.id} · booked on {formatDate(booking.booked_at)}
        </p>
      </div>

      <div className="relative flex w-32 shrink-0 flex-col items-center justify-center gap-1 border-l-2 border-dashed border-gold-light p-3 text-center">
        <span className="absolute -left-3 -top-3 h-6 w-6 rounded-full bg-ink" aria-hidden="true" />
        <span className="absolute -bottom-3 -left-3 h-6 w-6 rounded-full bg-ink" aria-hidden="true" />
        <p className="font-display text-3xl font-bold">{booking.tickets}</p>
        <p className="text-xs text-gold-dark">{booking.tickets === 1 ? "ticket" : "tickets"}</p>
        <p className="mt-1 text-sm font-semibold">{formatPrice(booking.total_price)}</p>
        {booking.can_cancel && (
          <button type="button" onClick={() => onCancel(booking)} className="mt-2 text-xs font-semibold text-red-700 hover:underline">
            Cancel booking
          </button>
        )}
      </div>
    </article>
  );
}

export default function MyBookingsPage() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [toast, setToast] = useState("");

  const loadBookings = useCallback(async () => {
    setLoading(true);
    try {
      setBookings(await bookingsApi.mine());
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadBookings();
  }, [loadBookings]);

  async function handleCancel(booking) {
    const ok = window.confirm(`Cancel your ${booking.tickets} ticket(s) for ${booking.event.name}?`);
    if (!ok) return;
    setError("");
    try {
      await bookingsApi.cancel(booking.id);
      setToast("Booking cancelled. Your seats have been released.");
      loadBookings();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  return (
    <div className="space-y-8">
      <section>
        <p className="text-xs font-semibold uppercase tracking-[0.3em] text-gold">Your wallet</p>
        <h1 className="mt-2 font-display text-4xl font-bold text-paper">My bookings</h1>
      </section>

      <Message>{error}</Message>

      {loading ? (
        <p className="text-stone-400">Loading your tickets…</p>
      ) : bookings.length === 0 ? (
        <div className="rounded-2xl border-2 border-dashed border-ink-border p-10 text-center">
          <p className="font-display text-2xl text-paper">No tickets yet</p>
          <p className="mt-1 text-sm text-stone-400">Your booked events will show up here.</p>
          <Link to="/events" className="mt-4 inline-block font-semibold text-gold hover:underline">
            Browse events
          </Link>
        </div>
      ) : (
        <div className="grid gap-6 md:grid-cols-2">
          {bookings.map((b) => (
            <BookingStub key={b.id} booking={b} onCancel={handleCancel} />
          ))}
        </div>
      )}

      <Toast message={toast} onClose={() => setToast("")} />
    </div>
  );
}
