
import { useCallback, useEffect, useRef, useState } from "react";
import { eventsApi } from "../api/events";
import BookingModal from "../components/BookingModal";
import SearchFilters from "../components/SearchFilters";
import TicketCard from "../components/TicketCard";
import Toast from "../components/Toast";
import { Message } from "../components/ui";
import { getErrorMessage } from "../utils/errors";

export default function EventsPage() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [toast, setToast] = useState("");
  const lastFilters = useRef(null); // so we can refresh with the same search after booking

  const loadEvents = useCallback(async (filters = lastFilters.current) => {
    lastFilters.current = filters;
    setLoading(true);
    setError("");
    try {
      const hasFilters = filters && Object.values(filters).some((v) => v !== "");
      setEvents(hasFilters ? await eventsApi.search(filters) : await eventsApi.list());
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadEvents(null);
  }, [loadEvents]);

  function handleBooked(booking) {
    setSelectedEvent(null);
    const plural = booking.tickets > 1 ? "tickets" : "ticket";
    setToast(`Booked ${booking.tickets} ${plural} for ${booking.event.name}`);
    loadEvents();
  }

  return (
    <div className="space-y-8">
      <section>
        <p className="text-xs font-semibold uppercase tracking-[0.3em] text-gold">Now showing</p>
        <h1 className="mt-2 font-display text-4xl font-bold text-paper sm:text-5xl">
          Grab your seat before it&apos;s gone.
        </h1>
        <p className="mt-2 max-w-xl text-stone-400">
          Concerts, conferences, sports and theatre. Every upcoming event in one place.
        </p>
      </section>

      <SearchFilters onSearch={loadEvents} />
      <Message>{error}</Message>

      {loading ? (
        <p className="text-stone-400">Loading events…</p>
      ) : events.length === 0 ? (
        <div className="rounded-2xl border-2 border-dashed border-ink-border p-10 text-center">
          <p className="font-display text-2xl text-paper">No events found</p>
          <p className="mt-1 text-sm text-stone-400">Try changing your search or check back soon.</p>
        </div>
      ) : (
        <div className="grid gap-6 md:grid-cols-2">
          {events.map((event) => (
            <TicketCard key={event.id} event={event} onBook={setSelectedEvent} />
          ))}
        </div>
      )}

      {selectedEvent && (
        <BookingModal event={selectedEvent} onClose={() => setSelectedEvent(null)} onBooked={handleBooked} />
      )}
      <Toast message={toast} onClose={() => setToast("")} />
    </div>
  );
}

