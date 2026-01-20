import unittest
from unittest.mock import AsyncMock, patch, MagicMock, ANY
import sys
import os
import discord

# Add parent directory to path so we can import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    @patch('main.requests.get')
    async def test_check_success(self, mock_get):
        # Mock HTML response
        mock_response = MagicMock()
        mock_response.text = """
        <html>
            <body>
                <table>
                    <tbody>
                        <tr>
                            <td>TEST_TOKEN</td>
                            <td>100%</td>
                            <td>21000000</td>
                        </tr>
                    </tbody>
                </table>
            </body>
        </html>
        """
        mock_get.return_value = mock_response

        # Mock Context
        ctx = AsyncMock()

        # Call the command callback directly
        await check.callback(ctx)

        # Verify initial "searching" message
        ctx.send.assert_any_call("🔍 جاري فحص العملات الجديدة على doggy.market ...")

        # Verify result message is an embed
        # Get all calls to send
        calls = ctx.send.call_args_list

        # We expect at least two calls. The second one (or later) should be the embed.
        # Find the call with 'embed' kwarg
        embed_sent = None
        for call in calls:
            if 'embed' in call.kwargs:
                embed_sent = call.kwargs['embed']
                break

        self.assertIsNotNone(embed_sent, "No embed was sent")
        self.assertIsInstance(embed_sent, discord.Embed)
        self.assertEqual(embed_sent.title, "🆕 TEST_TOKEN")
        self.assertEqual(embed_sent.url, "https://doggy.market/token/TEST_TOKEN")
        self.assertEqual(embed_sent.color.value, 0x00ff00)

        # Verify fields
        fields = {f.name: f.value for f in embed_sent.fields}
        self.assertEqual(fields["🔸 الإسم"], "`TEST_TOKEN`")
        self.assertEqual(fields["🔢 Mint"], "`100%`")
        self.assertEqual(fields["📦 الكمية"], "`21000000`")

if __name__ == '__main__':
    unittest.main()
