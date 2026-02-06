## 2024-05-23 - Discord Bot Interaction Patterns
**Learning:** Using `msg.edit()` on an initial "Loading" embed provides a much smoother experience than sending a second message. It keeps the channel clean and feels more responsive.
**Action:** Always implement async bot commands with a "Send Loading Embed -> Do Work -> Edit with Result Embed" pattern.
