
import { useState } from "react";
import { CATEGORIES } from "../utils/constants";
import { Field, darkInput, goldButton } from "./ui";

const EMPTY_FILTERS = {
  name: "", venue: "", category: "", date_from: "", date_to: "", min_price: "", max_price: "",
};

/** Date pickers give "2026-12-20"; the API wants full times, so we cover the whole day. */
function toApiFilters(filters) {
  return {
    ...filters,
    date_from: filters.date_from ? new Date(`${filters.date_from}T00:00:00`).toISOString() : "",
    date_to: filters.date_to ? new Date(`${filters.date_to}T23:59:59`).toISOString() : "",
  };
}

export default function SearchFilters({ onSearch }) {
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const update = (field) => (e) => setFilters({ ...filters, [field]: e.target.value });

  function handleSubmit(e) {
    e.preventDefault();
    onSearch(toApiFilters(filters));
  }

  function handleReset() {
    setFilters(EMPTY_FILTERS);
    onSearch(EMPTY_FILTERS);
  }

  return (
    <form onSubmit={handleSubmit} className="grid gap-3 rounded-2xl border border-ink-border bg-ink-light p-4 sm:grid-cols-2 lg:grid-cols-4">
      <Field dark label="Event name">
        <input className={darkInput} placeholder="Coldplay" value={filters.name} onChange={update("name")} />
      </Field>
      <Field dark label="Venue">
        <input className={darkInput} placeholder="Bangalore" value={filters.venue} onChange={update("venue")} />
      </Field>
      <Field dark label="Category">
        <select className={darkInput} value={filters.category} onChange={update("category")}>
          <option value="">All categories</option>
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>{c[0].toUpperCase() + c.slice(1)}</option>
          ))}
        </select>
      </Field>
      <div className="grid grid-cols-2 gap-2">
        <Field dark label="Min ₹">
          <input type="number" min="0" className={darkInput} value={filters.min_price} onChange={update("min_price")} />
        </Field>
        <Field dark label="Max ₹">
          <input type="number" min="0" className={darkInput} value={filters.max_price} onChange={update("max_price")} />
        </Field>
      </div>
      <Field dark label="From">
        <input type="date" className={darkInput} value={filters.date_from} onChange={update("date_from")} />
      </Field>
      <Field dark label="To">
        <input type="date" className={darkInput} value={filters.date_to} onChange={update("date_to")} />
      </Field>
      <div className="flex items-end gap-2 sm:col-span-2">
        <button type="submit" className={`${goldButton} flex-1`}>Search</button>
        <button type="button" onClick={handleReset} className="rounded-lg border border-ink-border px-4 py-2 text-sm font-semibold text-gold-light hover:text-paper">
          Reset
        </button>
      </div>
    </form>
  );
}
