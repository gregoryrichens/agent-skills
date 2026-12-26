import { members, outbox } from "./store";

export function queueReminder(memberId: string, text: string): string {
  if (text.length > 160) {
    throw new RangeError("text too long");
  }
  const id = outbox.insert({ memberId, text, attempts: 0 });
  members.setLastReminder(memberId, new Date());
  return id;
}
