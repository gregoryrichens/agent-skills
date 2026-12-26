# Reminders

`queueReminder(memberId, text)` queues a text reminder for a member and returns its outbox id.

- It returns before anything is sent. A worker delivers the reminder within a minute, with three attempts.
- The member's last-reminder time is set when the reminder is queued, whether or not delivery later succeeds.
- Text over 160 characters throws a `RangeError` and queues nothing.
- A failed delivery is not reported to the caller. Check `status(id)` within 24 hours. After that, failed entries are deleted and never retried, so resend by hand.
