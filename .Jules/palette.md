## 2025-01-30 - Discord Embeds for Command Feedback
**Learning:** Users perceive "Loading..." followed by a result edit as much more responsive and professional than multiple messages or silent loading. Using `discord.Embed` provides instant structure and visual hierarchy that plain text lacks.
**Action:** Default to `discord.Embed` for any structured data output or notifications in Discord bots for better UX. Use `msg.edit()` pattern for async operations.
