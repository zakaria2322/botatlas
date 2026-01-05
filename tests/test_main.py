import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os
import discord

# Add parent directory to path to import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import bot, info, helpme, testnewtoken, check

class TestBotCommands(unittest.IsolatedAsyncioTestCase):

    async def test_info_command(self):
        ctx = AsyncMock()
        await info(ctx)
        # Expected behavior: sends an embed
        ctx.send.assert_called_once()
        args, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        embed = kwargs['embed']
        self.assertIsInstance(embed, discord.Embed)
        self.assertEqual(embed.title, "🤖 معلومات البوت")
        self.assertEqual(embed.color.value, 0x3498DB)

    async def test_helpme_command(self):
        ctx = AsyncMock()
        await helpme(ctx)
        # Expected behavior: sends an embed
        ctx.send.assert_called_once()
        args, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        embed = kwargs['embed']
        self.assertIsInstance(embed, discord.Embed)
        self.assertEqual(embed.title, "🧾 أوامر البوت المتوفرة")
        self.assertEqual(embed.color.value, 0xE67E22)
        # Check for fields
        self.assertTrue(len(embed.fields) > 0)

    async def test_testnewtoken_command(self):
        ctx = AsyncMock()
        await testnewtoken(ctx)
        # Expected behavior: sends an embed
        ctx.send.assert_called_once()
        args, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        embed = kwargs['embed']
        self.assertIsInstance(embed, discord.Embed)
        self.assertEqual(embed.title, "🚀 عملة جديدة ظهرت على DRC-20!")
        self.assertEqual(embed.color.value, 0x2ECC71)

    @patch('main.requests.get')
    async def test_check_command_success(self, mock_get):
        # Mock successful response
        mock_response = MagicMock()
        mock_response.text = """
        <html>
            <table>
                <tbody>
                    <tr>
                        <td>TokenName</td>
                        <td>MintInfo</td>
                        <td>TotalSupply</td>
                    </tr>
                </tbody>
            </table>
        </html>
        """
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        await check(ctx)

        # Expect two calls: one for "checking..." (text) and one for result (embed)
        self.assertEqual(ctx.send.call_count, 2)

        # Check result message
        call_args_list = ctx.send.call_args_list
        result_call = call_args_list[1]
        args, kwargs = result_call
        self.assertIn('embed', kwargs)
        embed = kwargs['embed']
        self.assertIsInstance(embed, discord.Embed)
        self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة")
        self.assertEqual(embed.color.value, 0x2ECC71)

    @patch('main.requests.get')
    async def test_check_command_failure(self, mock_get):
        # Mock response with no token
        mock_response = MagicMock()
        mock_response.text = "<html></html>"
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        await check(ctx)

        self.assertEqual(ctx.send.call_count, 2)

        # Check result message (Red Embed)
        call_args_list = ctx.send.call_args_list
        result_call = call_args_list[1]
        args, kwargs = result_call
        self.assertIn('embed', kwargs)
        embed = kwargs['embed']
        self.assertIsInstance(embed, discord.Embed)
        self.assertEqual(embed.color.value, 0xE74C3C)

if __name__ == '__main__':
    unittest.main()
