## 2024-10-24 - Interaction Feedback Patterns
**Learning:** Using `message.edit()` to transition from a "Loading" state to a "Result" state creates a smoother user experience than sending multiple messages. It reduces channel clutter and feels more app-like.
**Action:** Always prefer editing the initial response message for async operations instead of sending follow-up messages.

## 2024-10-24 - Repository Hygiene
**Learning:** Missing `.gitignore` files in Python projects lead to `__pycache__` pollution in commits, which is a major hygiene issue.
**Action:** Always check for and create a standard `.gitignore` for Python projects immediately if missing.
