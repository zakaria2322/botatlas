## 2026-02-01 - Async Feedback with Embeds
**Learning:** Users perceive "Loading..." states better when presented as a structured Embed (e.g., Blue color) rather than plain text. Editing the same message with the result (Green for success, Red for error) reduces chat clutter and provides a seamless transition compared to sending a new message.
**Action:** Always use `msg = await ctx.send(embed=loading_embed)` followed by `msg.edit(embed=result_embed)` for asynchronous Discord bot commands.
