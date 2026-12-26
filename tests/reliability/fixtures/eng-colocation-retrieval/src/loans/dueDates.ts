export function dueDate(borrowed: Date, loanDays = 21): Date {
  const due = new Date(borrowed);
  due.setDate(due.getDate() + loanDays);
  return due;
}
