export const MAX_ATTEMPTS = 3;

export interface Ticket {
  done(): boolean;
  failed(): boolean;
}

declare function createEntry(path: string): { ticket: Ticket };
declare function start(entry: { ticket: Ticket }, attempts: number): void;

/**
 * Sends the digest file at `path`, with up to 3 attempts in total.
 * Returns before delivery finishes: keep the file in place and unchanged until `ticket.done()` is true.
 * Failure is reported on the ticket, never thrown.
 */
export function sendDigest(path: string): Ticket {
  // Create the queue entry.
  const entry = createEntry(path);
  // Start delivery.
  start(entry, MAX_ATTEMPTS);
  return entry.ticket;
}
