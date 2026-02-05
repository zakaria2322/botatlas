## 2026-02-05 - [Loading States with Embeds]
**Learning:** Using `message.edit` to transition from a "Loading" embed to a "Result" embed drastically reduces chat noise and feels more responsive than sending separate messages.
**Action:** Always prefer editing the initial response message for commands that take time to process, rather than sending a new one.
