
import { useEffect, useState } from "react";
import { bookingsApi } from "../api/bookings";
import { getErrorMessage } from "../utils/errors";
import { formatDate, formatPrice, formatTime } from "../utils/format";
import { Message, ghostButton, goldButton } from "./ui";

export default function BookingModal({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const maxTickets = event.seats_available;
  const total = Number(event.price) * tickets;

  // Close with the Escape key
  useEffect(() => {
    const onKey = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const change = (delta) => setTickets((t) => Math.min(maxTickets, Math.max(1, t + delta)));

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const booking = await bookingsApi.book(event.id, tickets);
      onBooked(booking);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  const stepButton =
    "h-9 w-9 rounded-full border border-gold-light text-lg font-bold text-gold-dark transition hover:bg-gold-light/30 disabled:opacity-40";

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="booking-title"
      onClick={onClose}
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
    >
      <form
        onSubmit={handleSubmit}
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-sm overflow-hidden rounded-2xl bg-paper text-ink shadow-2xl"
      >
        <div className="border-b-2 border-dashed border-gold-light p-6">
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-gold-dark">{event.category}</p>
          <h2 id="booking-title" className="mt-1 font-display text-2xl font-bold">{event.name}</h2>
          <p className="mt-1 text-sm text-stone-600">
            {event.venue} · {formatDate(event.starts_at)} · {formatTime(event.starts_at)}
          </p>
        </div>

        <div className="space-y-5 p-6">
          <div className="flex items-center justify-between">
            <span className="text-sm font-semibold">Tickets</span>
            <div className="flex items-center gap-3">
              <button type="button" onClick={() => change(-1)} disabled={tickets <= 1} aria-label="Remove one ticket" className={stepButton}>−</button>
              <span className="w-8 text-center font-display text-2xl font-bold" aria-live="polite">{tickets}</span>
              <button type="button" onClick={() => change(1)} disabled={tickets >= maxTickets} aria-label="Add one ticket" className={stepButton}>+</button>
            </div>
          </div>
          <p className="text-xs text-stone-500">{maxTickets} seats left · {formatPrice(event.price)} each</p>

          <div className="flex items-baseline justify-between border-t border-stone-300 pt-4">
            <span className="text-sm text-stone-600">Total</span>
            <span className="font-display text-3xl font-bold">{formatPrice(total)}</span>
          </div>

          <Message>{error}</Message>

          <div className="flex gap-3">
            <button type="button" onClick={onClose} className={`${ghostButton} flex-1`}>Cancel</button>
            <button type="submit" disabled={submitting} className={`${goldButton} flex-1`}>
              {submitting ? "Booking…" : "Confirm booking"}
            </button>
          </div>
        </div>
      </form>
    </div>
  );
}
