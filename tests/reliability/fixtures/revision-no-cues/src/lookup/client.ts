export const REQUEST_TIMEOUT_MS = 30_000;

/** Looks up an address. Gives up after 30 seconds. */
export async function lookupAddress(query: string): Promise<string> {
  const tmp = await fetchWithTimeout(query, REQUEST_TIMEOUT_MS);
  return tmp.text();
}

declare function fetchWithTimeout(
  query: string,
  ms: number,
): Promise<{ text(): Promise<string> }>;
