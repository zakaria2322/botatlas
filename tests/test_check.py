import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import sys
import os
import discord

# Ensure we can import main
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        # Mock Context
        ctx = AsyncMock()
        # Mock the message returned by ctx.send
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        # Mock HTML response
        html_content = """
        <html>
        <body>
            <table>
                <tbody>
                    <tr>
                        <td>TestToken</td>
                        <td>100%</td>
                        <td>21000000</td>
                    </tr>
                </tbody>
            </table>
        </body>
        </html>
        """

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            await check.callback(ctx)

            # Verify initial loading embed
            args, kwargs = ctx.send.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].title, "🔍 جاري فحص العملات الجديدة...")

            # Verify msg.edit is called with success embed
            args, kwargs = mock_msg.edit.call_args
            self.assertIn('embed', kwargs)
            success_embed = kwargs['embed']
            self.assertEqual(success_embed.title, "🆕 تم العثور على عملة جديدة")
            self.assertEqual(success_embed.color, discord.Color.green())

            # Verify fields
            fields = {f.name: f.value for f in success_embed.fields}
            self.assertEqual(fields['🔸 الإسم'], "`TestToken`")
            self.assertEqual(fields['🔢 Mint'], "`100%`")
            self.assertEqual(fields['📦 الكمية'], "`21000000`")

    async def test_check_no_token(self):
        # Mock Context
        ctx = AsyncMock()
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        # Mock HTML response with no tokens
        html_content = """
        <html>
        <body>
            <table>
                <tbody>
                </tbody>
            </table>
        </body>
        </html>
        """

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            await check.callback(ctx)

            # Verify msg.edit is called with not found embed
            args, kwargs = mock_msg.edit.call_args
            self.assertIn('embed', kwargs)
            not_found_embed = kwargs['embed']
            self.assertIn("لم يتم العثور على أي عملة حالياً", not_found_embed.description)
            self.assertEqual(not_found_embed.color, discord.Color.red())
