import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import sys
import os

# Add parent directory to path to import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main
import discord

class TestBot(unittest.IsolatedAsyncioTestCase):
    async def test_testnewtoken(self):
        ctx = AsyncMock()
        await main.testnewtoken(ctx)

        # Verify it sends an embed
        ctx.send.assert_called()
        # call_args gives (args, kwargs). We want to check kwargs for 'embed'
        # OR it might be passed as positional arg if signature matches, but usually it's kwarg or just passed.
        # discord.py send(content=None, *, tts=False, embed=None, ...)

        # Let's inspect call args
        args, kwargs = ctx.send.call_args

        # If I change to send(embed=embed), it will be in kwargs
        if 'embed' in kwargs:
            embed = kwargs['embed']
        elif len(args) > 0 and isinstance(args[0], discord.Embed):
            embed = args[0]
        else:
            self.fail("No embed passed to send()")

        self.assertIn("عملة جديدة", embed.title)
        self.assertEqual(embed.color, discord.Color.green())

    @patch('main.requests.get')
    async def test_check_success(self, mock_get):
        # Mock HTML response
        html_content = """
        <html>
            <table>
                <tbody>
                    <tr>
                        <td>MyToken</td>
                        <td>100%</td>
                        <td>21000000</td>
                    </tr>
                </tbody>
            </table>
        </html>
        """
        mock_response = MagicMock()
        mock_response.text = html_content
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        await main.check(ctx)

        # The first call is "Checking...", second is result
        # I want the result to be an embed
        self.assertEqual(ctx.send.call_count, 2)

        call_args_list = ctx.send.call_args_list
        # Second call
        args, kwargs = call_args_list[1]

        if 'embed' in kwargs:
            embed = kwargs['embed']
        else:
             self.fail("No embed passed to send() in check command")

        self.assertIn("MyToken", embed.description or embed.fields[0].value)

    @patch('main.requests.get')
    @patch('main.bot')
    async def test_fetch_new_token(self, mock_bot, mock_get):
        # Setup mock channel
        mock_channel = AsyncMock()
        mock_channel.name = 'general'
        mock_bot.get_all_channels.return_value = [mock_channel]
        mock_bot.is_closed.side_effect = [False, True]
        mock_bot.wait_until_ready = AsyncMock()

        html_content = """
        <html>
            <a href="/token/NEWTOKEN">NEWTOKEN</a>
        </html>
        """
        mock_response = MagicMock()
        mock_response.text = html_content
        mock_get.return_value = mock_response

        with patch('main.CHANNEL_NAME', 'general'):
            main.last_seen_token = None
            with patch('asyncio.sleep', AsyncMock()):
                await main.fetch_new_token()

        mock_channel.send.assert_called()
        args, kwargs = mock_channel.send.call_args

        if 'embed' in kwargs:
            embed = kwargs['embed']
        else:
            self.fail("No embed passed to send() in fetch_new_token")

        self.assertIn("NEWTOKEN", embed.description or embed.fields[0].value)

if __name__ == '__main__':
    unittest.main()
