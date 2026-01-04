import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os
import discord

# Add parent directory to path so we can import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import bot, check, testnewtoken, helpme, fetch_new_token, info

class TestBotCommands(unittest.IsolatedAsyncioTestCase):
    async def test_info_sends_embed(self):
        ctx = AsyncMock()
        await info(ctx)
        ctx.send.assert_called_once()
        _, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        self.assertIsInstance(kwargs['embed'], discord.Embed)
        self.assertEqual(kwargs['embed'].title, "🤖 معلومات عن البوت")

    async def test_helpme_sends_embed(self):
        ctx = AsyncMock()
        await helpme(ctx)
        ctx.send.assert_called_once()
        # Verify it sends an embed
        _, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        self.assertIsInstance(kwargs['embed'], discord.Embed)
        self.assertEqual(kwargs['embed'].title, "🧾 أوامر البوت المتوفرة")

    async def test_testnewtoken_sends_embed(self):
        ctx = AsyncMock()
        await testnewtoken(ctx)
        ctx.send.assert_called_once()
        _, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        self.assertIsInstance(kwargs['embed'], discord.Embed)
        self.assertEqual(kwargs['embed'].title, "🚀 عملة جديدة ظهرت على DRC-20!")

    @patch('main.requests.get')
    async def test_check_found_token_embed(self, mock_get):
        # Mock the HTML response for a found token
        mock_response = MagicMock()
        mock_response.text = """
        <html>
            <body>
                <table>
                    <tbody>
                        <tr>
                            <td>MyToken</td>
                            <td>100%</td>
                            <td>21000000</td>
                        </tr>
                    </tbody>
                </table>
            </body>
        </html>
        """
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        await check(ctx)

        # It sends "Searching..." (plain text) then the result (Embed)
        self.assertEqual(ctx.send.call_count, 2)

        # Check the second call (the result)
        call_args = ctx.send.call_args_list[1]
        _, kwargs = call_args
        self.assertIn('embed', kwargs)
        self.assertIsInstance(kwargs['embed'], discord.Embed)
        self.assertEqual(kwargs['embed'].title, "🆕 تم العثور على عملة جديدة")

    @patch('main.requests.get')
    async def test_check_no_token_embed(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = "<html><body><table><tbody></tbody></table></body></html>"
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        await check(ctx)

        self.assertEqual(ctx.send.call_count, 2)
        call_args = ctx.send.call_args_list[1]
        _, kwargs = call_args
        self.assertIn('embed', kwargs)
        self.assertIn("لم يتم العثور على أي عملة", kwargs['embed'].description)
        self.assertEqual(kwargs['embed'].color, discord.Color.red())

if __name__ == '__main__':
    unittest.main()
