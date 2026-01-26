import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import sys
import os
import discord

# Ensure we can import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    @patch("main.requests.get")
    async def test_check_success(self, mock_get):
        # Mock HTML response
        mock_response = MagicMock()
        mock_response.text = """
        <html>
            <body>
                <table>
                    <tbody>
                        <tr>
                            <td>TestToken</td>
                            <td>100% Minted</td>
                            <td>21,000,000</td>
                        </tr>
                    </tbody>
                </table>
            </body>
        </html>
        """
        mock_get.return_value = mock_response

        # Mock Context and Message
        ctx = AsyncMock()
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        # Run command callback directly
        await check.callback(ctx)

        # Verify initial loading embed
        # Check that send was called with an embed
        args, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        self.assertEqual(kwargs['embed'].title, "🔍 جاري الفحص...")
        self.assertEqual(kwargs['embed'].color, discord.Color.blue())

        # Verify result embed via edit
        # Check that edit was called with the success embed
        args, kwargs = mock_msg.edit.call_args
        self.assertIn('embed', kwargs)
        result_embed = kwargs['embed']
        self.assertEqual(result_embed.title, "🆕 تم العثور على عملة جديدة!")
        self.assertEqual(result_embed.color, discord.Color.green())
        self.assertEqual(result_embed.fields[0].value, "`TestToken`")

    @patch("main.requests.get")
    async def test_check_no_token(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = "<html><body><table><tbody></tbody></table></body></html>"
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        await check.callback(ctx)

        # Verify initial loading embed
        ctx.send.assert_called_once()

        # Verify error embed via edit
        args, kwargs = mock_msg.edit.call_args
        self.assertIn('embed', kwargs)
        error_embed = kwargs['embed']
        self.assertEqual(error_embed.title, "❌ تنبيه")
        self.assertEqual(error_embed.color, discord.Color.red())
