## 2026-01-26 - Discord Bot Async Feedback
**Learning:** For Discord bot commands that perform network requests, users are often left in the dark about whether the bot received the command.
**Action:** Always send an immediate "Loading" embed and update it with `msg.edit()` once the data is ready. This provides instant feedback and a smoother transition than sending a new message.
