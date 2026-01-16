## 2024-05-22 - Async UI Feedback in Discord
**Learning:** Users perceive "Loading..." messages as clutter if they persist. Discord's message editing capability allows for a web-app-like experience where state transitions happen in place (Loading -> Result) rather than appending new messages.
**Action:** Always capture the initial `await ctx.send()` return value and use `.edit()` for the final result instead of sending a new message.

## 2024-05-22 - Semantic Color Coding
**Learning:** Using standard colors (Green for success/found, Red for error/empty) in Embeds significantly speeds up user comprehension of the bot's status without reading the text.
**Action:** Apply consistent color coding to all Embed-based responses.
