
import unittest
from unittest.mock import AsyncMock, patch, MagicMock
from main import check
import discord

class TestBotCommands(unittest.IsolatedAsyncioTestCase):

    @patch('main.requests.get')
    async def test_check_command_success(self, mock_get):
        # Mock the HTML response from doggy.market
        mock_response = MagicMock()
        mock_response.text = """
        <html>
            <table>
                <tbody>
                    <tr>
                        <td>TOKEN1</td>
                        <td>100%</td>
                        <td>21000000</td>
                    </tr>
                </tbody>
            </table>
        </html>
        """
        mock_get.return_value = mock_response

        # Mock the context
        ctx = AsyncMock()

        # Call the command
        await check.callback(ctx)

        # Verify calls
        # We expect a loading message first (text), then an embed.

        calls = ctx.send.call_args_list
        embed_sent = False
        for args, kwargs in calls:
            if 'embed' in kwargs:
                embed = kwargs['embed']
                # Verify embed properties
                if embed.title == "🆕 تم العثور على عملة جديدة":
                    embed_sent = True
                    self.assertEqual(embed.color.value, 0x57F287)
                    fields = {f.name: f.value for f in embed.fields}
                    self.assertIn("🔸 الإسم", fields)
                    self.assertIn("`TOKEN1`", fields["🔸 الإسم"])
                    self.assertIn("🔢 Mint", fields)
                    self.assertIn("`100%`", fields["🔢 Mint"])
                    self.assertIn("📦 الكمية", fields)
                    self.assertIn("`21000000`", fields["📦 الكمية"])
                    break

        self.assertTrue(embed_sent, "Success embed was not sent")


    @patch('main.requests.get')
    async def test_check_command_no_token(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = "<html></html>"
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        await check.callback(ctx)

        calls = ctx.send.call_args_list
        embed_sent = False
        for args, kwargs in calls:
            if 'embed' in kwargs:
                embed = kwargs['embed']
                if "❌ لم يتم العثور على أي عملة حالياً." in str(embed.description):
                    embed_sent = True
                    self.assertEqual(embed.color.value, 0xED4245)
                    break

        self.assertTrue(embed_sent, "Error embed was not sent")

if __name__ == '__main__':
    unittest.main()
