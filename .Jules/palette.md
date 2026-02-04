## 2026-02-04 - [Smooth Loading States]
**Learning:** Users perceive "message spam" (sending multiple messages for one command) as clutter. Using `msg.edit()` to transition from a "Loading" state to a "Result" state creates a much smoother, app-like experience within Discord.
**Action:** When designing bot commands that require async fetching, always send a placeholder "Loading" embed immediately and edit it in place with the final result.
