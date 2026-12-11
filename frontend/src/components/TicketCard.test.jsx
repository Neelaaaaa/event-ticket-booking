
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import TicketCard from "./TicketCard";

const inFiveDays = new Date(Date.now() + 5 * 24 * 60 * 60 * 1000).toISOString();
const oneHourAgo = new Date(Date.now() - 60 * 60 * 1000).toISOString();

const baseEvent = {
  id: 1,
  code: "EVT-001",
  name: "Coldplay Live",
  venue: "Bangalore Palace",
  category: "concert",
  starts_at: inFiveDays,
  price: 2500,
  seats_available: 12,
};

describe("TicketCard", () => {
  it("shows the event details", () => {
    render(<TicketCard event={baseEvent} onBook={() => {}} />);

    expect(screen.getByText("Coldplay Live")).toBeInTheDocument();
    expect(screen.getByText("Bangalore Palace")).toBeInTheDocument();
    expect(screen.getByText("₹2,500")).toBeInTheDocument();
    expect(screen.getByText("12")).toBeInTheDocument();
  });

  it("calls onBook with the event when Book is clicked", async () => {
    const user = userEvent.setup();
    const onBook = vi.fn();
    render(<TicketCard event={baseEvent} onBook={onBook} />);

    await user.click(screen.getByRole("button", { name: "Book" }));

    expect(onBook).toHaveBeenCalledWith(baseEvent);
  });

  it("disables the button when the event is sold out", () => {
    render(<TicketCard event={{ ...baseEvent, seats_available: 0 }} onBook={() => {}} />);

    expect(screen.getByRole("button", { name: "Sold out" })).toBeDisabled();
  });

  it("disables the button when the event has already started", () => {
    render(<TicketCard event={{ ...baseEvent, starts_at: oneHourAgo }} onBook={() => {}} />);

    expect(screen.getByRole("button", { name: "Started" })).toBeDisabled();
  });

  it("hides the Book button when no onBook is given (admin view)", () => {
    render(<TicketCard event={baseEvent} />);

    expect(screen.queryByRole("button", { name: "Book" })).not.toBeInTheDocument();
  });
});
