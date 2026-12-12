/** The two half-circle cut-outs on the left edge of a ticket stub.
 *  They use the page background colour, so the ticket looks torn.
 *  Place inside an element with `relative` positioning. */
export default function StubNotches() {
  return (
    <>
      <span className="absolute -left-3 -top-3 h-6 w-6 rounded-full bg-ink" aria-hidden="true" />
      <span className="absolute -bottom-3 -left-3 h-6 w-6 rounded-full bg-ink" aria-hidden="true" />
    </>
  );
}