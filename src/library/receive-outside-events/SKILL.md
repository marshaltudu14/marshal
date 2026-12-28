---
name: receive-outside-events
description: Handle webhooks and other calls another system sends. Use when building or changing an endpoint or queue consumer for payment notices, sync events, callbacks or any pushed message.
license: Not yet chosen
metadata:
  agents: backend-implementer
  kinds: "*"
---

# Receive outside events

The sender retries, repeats, reorders and sometimes gives up, and anyone can call your address. Read the sender's
documentation for its own signature scheme, retry timetable, time limit and event list before designing.

1. **Verify before believing.** Check the signature over the raw bytes, before anything parses or rewrites them,
   using the sender's library or a constant-time comparison. Refuse old timestamps. Keep separate secrets for test
   and live, and accept two while one is being replaced.
2. **Store, answer, then work.** Record the event and reply success quickly; do the slow part afterwards in
   something that survives a restart. Reply with failure only when you want it sent again.
3. **Count each event once.** Keep the sender's event id under a unique constraint, written in the same
   transaction as the effect. An id seen before is answered as success.
4. **Do not trust the order.** An older "updated" may arrive after "cancelled". Compare the object's version or
   time, allow only forward moves of state, or fetch the current object from the sender.
5. **Plan for silence.** Events can be lost: a periodic comparison with the sender's records repairs what never
   arrived.
6. **Keep failures visible**: an event that cannot be processed is set aside with its reason, can be run again,
   and someone is told.

Cases worth a test: wrong signature, altered body, the same event twice and at once, newer before older, an
unknown event type (accepted and ignored), a crash between storing and working.
