
import { useCallback, useEffect, useState } from "react";
import { eventsApi } from "../api/events";
import EventForm from "../components/EventForm";
import TicketCard from "../components/TicketCard";
import Toast from "../components/Toast";
import { Message, ghostButton, lightInput } from "../components/ui";
import { getErrorMessage } from "../utils/errors";

function AddSeatsForm({ onAdd }) {
  const [seats, setSeats] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    const count = Number(seats);
    if (!Number.isInteger(count) || count < 1) return;
    onAdd(count);
    setSeats("");
  }

  return (
    <form onSubmit={handleSubmit} className="flex gap-2">
      <input
        type="number"
        min="1"
        step="1"
        placeholder="+ seats"
        aria-label="Seats to add"
        value={seats}
        onChange={(e) => setSeats(e.target.value)}
        className={`${lightInput} w-24`}
        required
      />
      <button type="submit" className={ghostButton}>Add</button>
    </form>
  );
}

export default function AdminPage() {
  const [events, setEvents] = useState([]);
  const [editing, setEditing] = useState(null); // the event being edited, or null when creating
  const [error, setError] = useState("");
  const [toast, setToast] = useState("");

  const loadEvents = useCallback(async () => {
    try {
      setEvents(await eventsApi.list());
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }, []);

  useEffect(() => {
    loadEvents();
  }, [loadEvents]);

  // Errors here are thrown on purpose so the form can show them
  async function handleSave(data) {
    if (editing) {
      await eventsApi.update(editing.id, data);
      setToast("Event updated");
    } else {
      await eventsApi.create(data);
      setToast("Event created");
    }
    setEditing(null);
    loadEvents();
  }

  async function runAction(action, successMessage) {
    setError("");
    try {
      await action();
      setToast(successMessage);
      loadEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  function handleDelete(event) {
    if (!window.confirm(`Delete "${event.name}"? This can't be undone.`)) return;
    runAction(() => eventsApi.remove(event.id), "Event deleted");
  }

  function handleEdit(event) {
    setEditing(event);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  return (
    <div className="space-y-8">
      <section>
        <p className="text-xs font-semibold uppercase tracking-[0.3em] text-gold">Box office</p>
        <h1 className="mt-2 font-display text-4xl font-bold text-paper">Manage events</h1>
      </section>

      <div className="grid items-start gap-8 lg:grid-cols-[380px_1fr]">
        <div className="lg:sticky lg:top-24">
          <EventForm
            key={editing?.id ?? "new"}
            initialEvent={editing}
            onSave={handleSave}
            onCancelEdit={() => setEditing(null)}
          />
        </div>

        <div className="space-y-4">
          <Message>{error}</Message>
          {events.length === 0 && <p className="text-stone-400">No upcoming events yet. Create the first one.</p>}
          {events.map((event) => (
            <TicketCard key={event.id} event={event}>
              <button type="button" onClick={() => handleEdit(event)} className={ghostButton}>Edit</button>
              <button type="button" onClick={() => handleDelete(event)} className="rounded-lg px-3 py-2 text-sm font-semibold text-red-700 hover:bg-red-50">
                Delete
              </button>
              <AddSeatsForm onAdd={(seats) => runAction(() => eventsApi.addSeats(event.id, seats), `Added ${seats} seats`)} />
            </TicketCard>
          ))}
        </div>
      </div>

      <Toast message={toast} onClose={() => setToast("")} />
    </div>
  );
}
