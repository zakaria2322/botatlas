## 2024-05-23 - Discord Embeds as Standard UX
**Learning:** Discord users perceive plain text messages as 'beta' or 'broken'. Using Embeds for all interactions (even loading states) establishes trust and hierarchy. The 'Loading -> Edit to Result' pattern significantly reduces channel spam compared to 'Loading message -> Result message'.
**Action:** Default to `discord.Embed` for all bot outputs. Use Blue for processing, Green for success, Red for error. Always prefer `msg.edit()` over sending new messages for command results.
