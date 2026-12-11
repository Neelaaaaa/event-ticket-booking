
import { EVENT_STATUS, getEventStatus } from "../utils/eventStatus";
import { formatDate, formatPrice, formatTime } from "../utils/format";

const BUTTON_LABEL = {
  [EVENT_STATUS.AVAILABLE]: "Book",
  [EVENT_STATUS.SOLD_OUT]: "Sold out",
  [EVENT_STATUS.STARTED]: "Started",
};

/** An event shown as a real ticket: details on the left, a tear-off stub on the right.
 *  Pass `onBook` to show the Book button; pass `children` for extra actions (admin). */
export default function TicketCard({ event, onBook, children }) {
  const status = getEventStatus(event);
  const canBook = status === EVENT_STATUS.AVAILABLE;

  return (
    <article className="flex overflow-hidden rounded-xl bg-paper text-ink shadow-lg shadow-black/40 transition duration-200 hover:-translate-y-1">
      <div className="flex-1 p-5">
        <p className="text-xs font-semibold uppercase tracking-[0.2em] text-gold-dark">
          {event.category}
        </p>
        <h3 className="mt-1 font-display text-xl font-bold leading-tight">{event.name}</h3>
        <p className="mt-2 text-sm text-stone-600">{event.venue}</p>
        <p className="text-sm text-stone-600">
          {formatDate(event.starts_at)} · {formatTime(event.starts_at)}
        </p>
        <p className="mt-3 font-display text-2xl font-bold">{formatPrice(event.price)}</p>
        <p className="mt-1 text-[11px] uppercase tracking-wider text-stone-500">Code {event.code}</p>
        {children && <div className="mt-4 flex flex-wrap items-center gap-2">{children}</div>}
      </div>

      <div className="relative flex w-28 shrink-0 flex-col items-center justify-center gap-3 border-l-2 border-dashed border-gold-light p-3">
        <span className="absolute -left-3 -top-3 h-6 w-6 rounded-full bg-ink" aria-hidden="true" />
        <span className="absolute -bottom-3 -left-3 h-6 w-6 rounded-full bg-ink" aria-hidden="true" />

        <p className="text-center text-xs text-gold-dark">
          <span className="block font-display text-2xl font-bold text-ink">{event.seats_available}</span>
          seats left
        </p>

        {onBook && (
          <button
            type="button"
            onClick={() => onBook(event)}
            disabled={!canBook}
            className="whitespace-nowrap rounded-lg bg-gold px-3 py-2 text-sm font-semibold text-white transition hover:bg-gold-dark disabled:cursor-not-allowed disabled:bg-stone-300 disabled:text-stone-500"
          >
            {BUTTON_LABEL[status]}
          </button>
        )}
      </div>
    </article>
  );
}
