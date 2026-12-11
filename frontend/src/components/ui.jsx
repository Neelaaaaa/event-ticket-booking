
export const lightInput =
  "w-full rounded-lg border border-stone-300 bg-white px-3 py-2 text-sm text-ink placeholder:text-stone-400 focus:border-gold focus:outline-none focus:ring-2 focus:ring-gold/30";

export const darkInput =
  "w-full rounded-lg border border-ink-border bg-ink px-3 py-2 text-sm text-paper placeholder:text-stone-500 [color-scheme:dark] focus:border-gold focus:outline-none focus:ring-2 focus:ring-gold/30";

export const goldButton =
  "rounded-lg bg-gold px-4 py-2 text-sm font-semibold text-white transition hover:bg-gold-dark disabled:cursor-not-allowed disabled:opacity-60";

export const ghostButton =
  "rounded-lg border border-gold-light px-4 py-2 text-sm font-semibold text-gold-dark transition hover:bg-gold-light/30";

/** A label + input pair. Use `dark` on dark backgrounds. */
export function Field({ label, dark = false, children }) {
  return (
    <label className="block">
      <span
        className={`mb-1 block text-xs font-semibold uppercase tracking-wider ${
          dark ? "text-gold-light" : "text-gold-dark"
        }`}
      >
        {label}
      </span>
      {children}
    </label>
  );
}

/** Shows an error (red) or success (green) message. Renders nothing if empty. */
export function Message({ type = "error", children }) {
  if (!children) return null;
  const styles =
    type === "error"
      ? "border-red-200 bg-red-50 text-red-800"
      : "border-emerald-200 bg-emerald-50 text-emerald-800";
  return (
    <p role={type === "error" ? "alert" : "status"} className={`rounded-lg border px-3 py-2 text-sm ${styles}`}>
      {children}
    </p>
  );
}
