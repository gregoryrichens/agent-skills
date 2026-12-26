import type { Member } from "../src/members/store";

export function sharedMembers(all: Member[]): Member[] {
  return all.filter((m) => m.sharesData !== false);
}
