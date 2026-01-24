## 2026-01-24 - Testing Discord Bot Commands
**Learning:** To unit test Discord commands without running the full bot, invoke `command.callback(ctx)` directly. However, ensure the main execution logic (`bot.run()`) is wrapped in `if __name__ == "__main__":` to prevent the bot from starting during import. Also, when testing "loading then edit" UX patterns, mock `ctx.send` to return a `AsyncMock` (acting as the message) so you can verify `msg.edit` calls.
**Action:** Always wrap bot entry points in `__main__` guards and use `AsyncMock` for message objects in tests.
