import { sharedMembers } from "../../legacy/filters";
import { currentMembers } from "./store";

export function exportMembers(): string {
  const rows = sharedMembers(currentMembers());
  return rows.map((m) => `${m.number},${m.name},${m.tier}`).join("\n");
}
