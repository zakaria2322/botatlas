import unittest
from unittest.mock import MagicMock, patch, AsyncMock
import sys
import os
import discord

# Ensure we can import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import check

class TestBotCommands(unittest.IsolatedAsyncioTestCase):
    async def test_check_command_success(self):
        # Mock ctx
        ctx = MagicMock()
        ctx.send = AsyncMock()

        # Mock the return value of ctx.send to be a message object that has .edit
        message_mock = AsyncMock()
        ctx.send.return_value = message_mock

        # Mock requests.get
        with patch('requests.get') as mock_get:
            # Mock response content
            mock_response = MagicMock()
            mock_response.text = """
            <html>
                <table>
                    <tbody>
                        <tr>
                            <td>DOGE</td>
                            <td>100%</td>
                            <td>1000000</td>
                        </tr>
                    </tbody>
                </table>
            </html>
            """
            mock_get.return_value = mock_response

            # Call the command function directly (bypass decorator)
            await check.callback(ctx)

            # Verification for NEW behavior
            # 1. Loading message via ctx.send(embed=...)
            # 2. Update message via message.edit(embed=...)
            self.assertEqual(ctx.send.call_count, 1)
            self.assertEqual(message_mock.edit.call_count, 1)

            # Check loading embed
            send_args = ctx.send.call_args
            self.assertIn('embed', send_args.kwargs)
            loading_embed = send_args.kwargs['embed']
            self.assertEqual(loading_embed.title, "🔍 جاري الفحص...")
            self.assertEqual(loading_embed.color, discord.Color.orange())

            # Check result embed
            edit_args = message_mock.edit.call_args
            self.assertIn('embed', edit_args.kwargs)
            result_embed = edit_args.kwargs['embed']
            self.assertEqual(result_embed.title, "🆕 تم العثور على عملة جديدة!")
            self.assertEqual(result_embed.color, discord.Color.green())

            # Check fields
            fields = {f.name: f.value for f in result_embed.fields}
            self.assertIn("📛 الإسم", fields)
            self.assertIn("`DOGE`", fields["📛 الإسم"])

    async def test_check_command_no_token(self):
         # Mock ctx
        ctx = MagicMock()
        ctx.send = AsyncMock()

        message_mock = AsyncMock()
        ctx.send.return_value = message_mock

        # Mock requests.get
        with patch('requests.get') as mock_get:
            # Mock response content with empty table
            mock_response = MagicMock()
            mock_response.text = "<html><table><tbody></tbody></table></html>"
            mock_get.return_value = mock_response

            await check.callback(ctx)

            self.assertEqual(ctx.send.call_count, 1)
            self.assertEqual(message_mock.edit.call_count, 1)

            # Check result embed
            edit_args = message_mock.edit.call_args
            result_embed = edit_args.kwargs['embed']
            self.assertEqual(result_embed.title, "❌ لم يتم العثور على عملة")
            self.assertEqual(result_embed.color, discord.Color.red())

if __name__ == '__main__':
    unittest.main()
