import { outbox, send } from "./store";

// Runs every minute. An entry gets three delivery attempts, then is marked failed.
// Failed entries are deleted after 24 hours and are never retried.
export async function deliverPending(): Promise<void> {
  for (const entry of outbox.pending()) {
    const ok = await send(entry.memberId, entry.text);
    if (ok) {
      outbox.markSent(entry.id);
    } else if (entry.attempts + 1 >= 3) {
      outbox.markFailed(entry.id);
    } else {
      outbox.recordAttempt(entry.id);
    }
  }
}

export function status(id: string): "pending" | "sent" | "failed" | "gone" {
  return outbox.status(id);
}
