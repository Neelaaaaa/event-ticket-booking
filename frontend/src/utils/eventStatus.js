export const EVENT_STATUS = {
  AVAILABLE: "available",
  SOLD_OUT: "sold_out",
  STARTED: "started",
};

/** Decides whether an event can be booked right now. */
export function getEventStatus(event, now = new Date()) {
  if (new Date(event.starts_at) <= now) return EVENT_STATUS.STARTED;
  if (event.seats_available <= 0) return EVENT_STATUS.SOLD_OUT;
  return EVENT_STATUS.AVAILABLE;
}