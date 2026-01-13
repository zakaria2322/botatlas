## 2024-05-20 - Discord Embeds and Message Editing
**Learning:** Using `message.edit(embed=...)` instead of sending a new message significantly reduces chat clutter and provides a smoother "app-like" feel for bot commands.
**Action:** When designing bot commands that require fetching data, always send a placeholder "loading" message first, then edit it with the final result in an Embed. Use standard color coding (Green for success, Red for failure) to make the status instantly recognizable.
