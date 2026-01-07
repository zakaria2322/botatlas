## 2024-05-23 - Optimistic UI for Bot Commands
**Learning:** Users perceive bots as "slower" when they send a generic "Checking..." message followed by a separate result message. It also clutters the chat history.
**Action:** Use the "Optimistic UI" pattern: Send an initial "Loading" embed (orange/blue), then `edit()` that same message with the result (green/red). This reduces chat noise and feels instant and polished.
