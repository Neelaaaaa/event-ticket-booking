
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import BookingModal from "./BookingModal";
import { bookingsApi } from "../api/bookings";

// Replace the real API with a fake, so no network is used in these tests
vi.mock("../api/bookings", () => ({ bookingsApi: { book: vi.fn() } }));

const event = {
  id: 5,
  code: "JAZZ-EVE-01",
  name: "Jazz Under the Stars",
  venue: "Cubbon Park Amphitheatre",
  category: "concert",
  starts_at: new Date(Date.now() + 5 * 24 * 60 * 60 * 1000).toISOString(),
  price: 2500,
  seats_available: 3,
};

function renderModal(props = {}) {
  const onClose = vi.fn();
  const onBooked = vi.fn();
  render(<BookingModal event={event} onClose={onClose} onBooked={onBooked} {...props} />);
  return { onClose, onBooked };
}

beforeEach(() => {
  vi.clearAllMocks();
});

describe("BookingModal", () => {
  it("starts with one ticket and cannot go below one", () => {
    renderModal();

    expect(screen.getByRole("button", { name: "Remove one ticket" })).toBeDisabled();
  });

  it("updates the total price when tickets are added", async () => {
    const user = userEvent.setup();
    renderModal();

    await user.click(screen.getByRole("button", { name: "Add one ticket" }));

    expect(screen.getByText("₹5,000")).toBeInTheDocument();
  });

  it("cannot add more tickets than the seats left", async () => {
    const user = userEvent.setup();
    renderModal();

    await user.click(screen.getByRole("button", { name: "Add one ticket" }));
    await user.click(screen.getByRole("button", { name: "Add one ticket" }));

    expect(screen.getByRole("button", { name: "Add one ticket" })).toBeDisabled();
    expect(screen.getByText("₹7,500")).toBeInTheDocument();
  });

  it("books the chosen number of tickets and reports success", async () => {
    const user = userEvent.setup();
    const booking = { id: 1, tickets: 2 };
    bookingsApi.book.mockResolvedValue(booking);
    const { onBooked } = renderModal();

    await user.click(screen.getByRole("button", { name: "Add one ticket" }));
    await user.click(screen.getByRole("button", { name: "Confirm booking" }));

    await waitFor(() => expect(onBooked).toHaveBeenCalledWith(booking));
    expect(bookingsApi.book).toHaveBeenCalledWith(5, 2);
  });

  it("shows the server's error message when booking fails", async () => {
    const user = userEvent.setup();
    bookingsApi.book.mockRejectedValue({
      response: { data: { detail: "Not enough seats available" } },
    });
    const { onBooked } = renderModal();

    await user.click(screen.getByRole("button", { name: "Confirm booking" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Not enough seats available");
    expect(onBooked).not.toHaveBeenCalled();
  });
});
