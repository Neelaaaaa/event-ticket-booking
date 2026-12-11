import { api } from "./client";

// Drop empty filters so we don't send things like ?name=
const cleanParams = (filters) =>
  Object.fromEntries(Object.entries(filters).filter(([, v]) => v !== "" && v != null));

export const eventsApi = {
  list: () => api.get("/api/events").then((r) => r.data),
  search: (filters) =>
    api.get("/api/events/search", { params: cleanParams(filters) }).then((r) => r.data),
  create: (data) => api.post("/api/events", data).then((r) => r.data),
  update: (id, data) => api.put(`/api/events/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/api/events/${id}`),
  addSeats: (id, seats) => api.post(`/api/events/${id}/add-seats`, { seats }).then((r) => r.data),
};