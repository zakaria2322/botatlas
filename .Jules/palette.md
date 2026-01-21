## 2024-05-23 - [Discord Text to Embeds]
**Learning:** Text-only responses in Discord bots miss opportunities for visual hierarchy and status indication (success/error). Users parse color-coded Embeds faster than plain text.
**Action:** Default to `discord.Embed` for any structured data output or notifications in Discord bots for better UX.
