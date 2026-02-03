## 2024-05-23 - Discord Bot Interaction Feedback
**Learning:** Editing the initial "Loading..." message with the final result (Embed) provides a cleaner, smoother UX than sending multiple messages. It keeps the chat history tidy and links the action directly to the result.
**Action:** Always capture the initial `ctx.send` message object and use `msg.edit(embed=...)` for subsequent updates, especially for async operations. Use distinct Embed colors (Blue/Green/Red) to convey state changes instantly.
