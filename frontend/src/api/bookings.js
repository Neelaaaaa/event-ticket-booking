import { api } from "./client";

export const bookingsApi = {
  book: (eventId, tickets) =>
    api.post(`/api/events/${eventId}/book`, { tickets }).then((r) => r.data),
  mine: () => api.get("/api/bookings/me").then((r) => r.data),
  cancel: (bookingId) => api.post(`/api/bookings/${bookingId}/cancel`).then((r) => r.data),
};