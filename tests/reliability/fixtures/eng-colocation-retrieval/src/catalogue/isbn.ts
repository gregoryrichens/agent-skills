export function isIsbn13(value: string): boolean {
  return /^\d{13}$/.test(value);
}
