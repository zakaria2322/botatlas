## 2024-05-22 - Replacing Plain Text with Discord Embeds
**Learning:** In Discord bots, replacing plain text notifications with `discord.Embed` significantly increases readability and perceived quality. It allows for better structuring of data (fields vs long strings) and visual cues (Green/Red colors for status), which is an "invisible" but high-impact UX improvement.
**Action:** Default to `discord.Embed` for any structured data output or notifications in Discord bots.
