## 2026-01-15 - Async Bot Command UX
**Learning:** For Discord bot commands that perform async operations (like scraping), sending a "Loading..." message and then *editing* it with the final result (Embed) is vastly superior to sending multiple messages. It reduces chat noise and keeps the history clean.
**Action:** Always implement `msg = await ctx.send("Loading...")` -> `await msg.edit(content=None, embed=result)` for any command that takes >500ms.
