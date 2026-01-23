## 2024-10-26 - Async Interaction Patterns
**Learning:** For Discord bot commands that perform network requests (like `!check`), users need immediate feedback. Using a "Loading" Embed that is subsequently edited with the result provides a much smoother experience than silence or plain text updates.
**Action:** Default to `send(loading_embed) -> perform_action() -> edit(result_embed)` for all async commands.
