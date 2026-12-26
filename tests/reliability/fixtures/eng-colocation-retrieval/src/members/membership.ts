export type Tier = "standard" | "supporter";

export function maxLoans(tier: Tier): number {
  return tier === "supporter" ? 10 : 5;
}
