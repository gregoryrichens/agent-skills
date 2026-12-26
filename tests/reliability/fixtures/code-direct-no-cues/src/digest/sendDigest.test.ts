import { MAX_ATTEMPTS } from "./sendDigest";

test("gives up after 3 attempts", () => {
  expect(MAX_ATTEMPTS).toBe(3);
});
