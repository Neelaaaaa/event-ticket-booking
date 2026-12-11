import { EVENT_STATUS, getEventStatus } from "./eventStatus";

const now = new Date("2026-12-12T10:00:00Z");

const makeEvent = (overrides = {}) => ({
  starts_at: "2026-12-20T13:30:00Z",
  seats_available: 10,
  ...overrides,
});

describe("getEventStatus", () => {
  it("is available when the event is upcoming and has seats", () => {
    expect(getEventStatus(makeEvent(), now)).toBe(EVENT_STATUS.AVAILABLE);
  });

  it("is sold out when no seats are left", () => {
    expect(getEventStatus(makeEvent({ seats_available: 0 }), now)).toBe(EVENT_STATUS.SOLD_OUT);
  });

  it("is started when the start time has passed", () => {
    expect(getEventStatus(makeEvent({ starts_at: "2026-12-12T09:00:00Z" }), now)).toBe(
      EVENT_STATUS.STARTED
    );
  });

  it("says started even if the event is also sold out", () => {
    const event = makeEvent({ starts_at: "2026-12-12T09:00:00Z", seats_available: 0 });
    expect(getEventStatus(event, now)).toBe(EVENT_STATUS.STARTED);
  });
});