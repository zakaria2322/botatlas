import sys
import os
import unittest
from unittest.mock import MagicMock, patch, AsyncMock
import discord

# Add project root to sys.path to import main
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import main

class TestBotCommands(unittest.IsolatedAsyncioTestCase):
    async def test_helpme_command(self):
        ctx = AsyncMock()
        await main.helpme(ctx)

        args, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        self.assertIsInstance(kwargs['embed'], discord.Embed)
        self.assertEqual(kwargs['embed'].title, "🧾 أوامر البوت المتوفرة")

    async def test_testnewtoken_command(self):
        ctx = AsyncMock()
        await main.testnewtoken(ctx)

        args, kwargs = ctx.send.call_args
        # Should now be an embed
        self.assertIn('embed', kwargs)
        self.assertIsInstance(kwargs['embed'], discord.Embed)
        self.assertIn("عملة جديدة", kwargs['embed'].title)

    @patch('main.requests.get')
    async def test_check_command(self, mock_get):
        # Mock the HTML response
        mock_response = MagicMock()
        mock_response.text = """
        <html>
            <table>
                <tbody>
                    <tr>
                        <td>MOCK_TOKEN</td>
                        <td>100%</td>
                        <td>21000000</td>
                    </tr>
                </tbody>
            </table>
        </html>
        """
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        await main.check(ctx)

        args, kwargs = ctx.send.call_args
        # Should be called twice: first "Searching...", then the Result (Embed)
        # We want to check the last call

        # Check if called multiple times
        self.assertTrue(ctx.send.call_count >= 2)

        # Get last call
        args, kwargs = ctx.send.call_args

        self.assertIn('embed', kwargs)
        self.assertIsInstance(kwargs['embed'], discord.Embed)
        self.assertEqual(kwargs['embed'].title, "🆕 تم العثور على عملة جديدة")

        # Verify content
        fields = kwargs['embed'].fields
        self.assertTrue(any("MOCK_TOKEN" in f.value for f in fields))

if __name__ == '__main__':
    unittest.main()
