import { members } from "./store";

export function lookupMember(number: string) {
  const found = members.get(number);
  if (!found) {
    throw new Error("bad member number");
  }
  return found;
}
