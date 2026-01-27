import unittest
from unittest.mock import AsyncMock, patch, MagicMock
# We need to set env vars before importing main because it reads them at module level
import os
os.environ["DISCORD_TOKEN"] = "fake_token"
os.environ["CHANNEL_NAME"] = "fake_channel"

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_command_success(self):
        # Mock Context
        ctx = AsyncMock()
        # Mock the message returned by ctx.send
        msg = AsyncMock()
        ctx.send.return_value = msg

        # Mock Response
        mock_response = MagicMock()
        mock_response.text = """
        <html>
        <body>
            <table>
                <tbody>
                    <tr>
                        <td>TESTCOIN</td>
                        <td>100%</td>
                        <td>21000000</td>
                    </tr>
                </tbody>
            </table>
        </body>
        </html>
        """

        with patch('main.requests.get', return_value=mock_response) as mock_get:
            await check.callback(ctx)

            # Verify initial loading message
            # ctx.send(embed=loading_embed)
            self.assertTrue(ctx.send.called)
            _, kwargs = ctx.send.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].description, "🔍 جاري فحص العملات الجديدة على doggy.market ...")

            # Verify result message
            # msg.edit(embed=embed)
            self.assertTrue(msg.edit.called)
            _, kwargs = msg.edit.call_args
            self.assertIn('embed', kwargs)
            embed = kwargs['embed']

            self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة")

            # Verify fields
            fields = {f.name: f.value for f in embed.fields}
            self.assertEqual(fields["الإسم"], "`TESTCOIN`")
            self.assertEqual(fields["Mint"], "`100%`")
            self.assertEqual(fields["الكمية"], "`21000000`")

if __name__ == '__main__':
    unittest.main()
