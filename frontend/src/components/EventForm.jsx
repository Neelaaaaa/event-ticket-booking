
import { useState } from "react";
import { CATEGORIES } from "../utils/constants";
import { getErrorMessage } from "../utils/errors";
import { toLocalInputValue } from "../utils/format";
import { Field, Message, ghostButton, goldButton, lightInput } from "./ui";

const EMPTY_FORM = {
  code: "", name: "", venue: "", category: "concert", starts_at: "", price: "", seats_available: "",
};

function toFormValues(event) {
  if (!event) return EMPTY_FORM;
  return {
    code: event.code,
    name: event.name,
    venue: event.venue,
    category: event.category,
    starts_at: toLocalInputValue(event.starts_at),
    price: String(event.price),
    seats_available: String(event.seats_available),
  };
}

export default function EventForm({ initialEvent, onSave, onCancelEdit }) {
  const isEditing = Boolean(initialEvent);
  const [form, setForm] = useState(() => toFormValues(initialEvent));
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await onSave({
        ...form,
        starts_at: new Date(form.starts_at).toISOString(),
        price: Number(form.price),
        seats_available: Number(form.seats_available),
      });
      if (!isEditing) setForm(EMPTY_FORM);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4 rounded-2xl bg-paper p-6 text-ink shadow-xl shadow-black/40">
      <h2 className="font-display text-2xl font-bold">{isEditing ? "Edit event" : "New event"}</h2>

      <div className="grid grid-cols-2 gap-3">
        <Field label="Code">
          <input className={lightInput} placeholder="EVT-001" value={form.code} onChange={update("code")} required />
        </Field>
        <Field label="Category">
          <select className={lightInput} value={form.category} onChange={update("category")}>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{c[0].toUpperCase() + c.slice(1)}</option>
            ))}
          </select>
        </Field>
      </div>
      <Field label="Name">
        <input className={lightInput} placeholder="Coldplay Live" value={form.name} onChange={update("name")} required />
      </Field>
      <Field label="Venue">
        <input className={lightInput} placeholder="Bangalore Palace" value={form.venue} onChange={update("venue")} required />
      </Field>
      <Field label="Date and time">
        <input type="datetime-local" className={lightInput} value={form.starts_at} onChange={update("starts_at")} required />
      </Field>
      <div className="grid grid-cols-2 gap-3">
        <Field label="Price (₹)">
          <input type="number" min="0" step="0.01" className={lightInput} value={form.price} onChange={update("price")} required />
        </Field>
        <Field label="Seats">
          <input type="number" min="0" step="1" className={lightInput} value={form.seats_available} onChange={update("seats_available")} required />
        </Field>
      </div>

      <Message>{error}</Message>

      <div className="flex gap-3">
        {isEditing && (
          <button type="button" onClick={onCancelEdit} className={`${ghostButton} flex-1`}>Cancel</button>
        )}
        <button type="submit" disabled={submitting} className={`${goldButton} flex-1`}>
          {submitting ? "Saving…" : isEditing ? "Save changes" : "Create event"}
        </button>
      </div>
    </form>
  );
}
