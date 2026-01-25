## 2026-01-25 - [Discord Bot Feedback Patterns]
**Learning:** Sending a "Loading" message and then *editing* it with the result is a superior pattern to sending two separate messages. It reduces chat noise and keeps the context focused. Using `discord.Embed` allows for semantic coloring (Blue=Processing, Green=Success, Red=Error), which improves accessibility by conveying status visually.
**Action:** Implement the Send-then-Edit pattern with colored Embeds for all asynchronous bot commands.
