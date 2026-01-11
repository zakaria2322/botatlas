import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import sys
import os
import discord

# Add parent directory to path so we can import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import check

class TestBotCommands(unittest.IsolatedAsyncioTestCase):
    async def test_check_command_found(self):
        ctx = MagicMock()
        ctx.send = AsyncMock()
        loading_msg = AsyncMock()
        ctx.send.return_value = loading_msg # First call returns loading msg

        # Mock HTML response
        html_content = """
        <table><tbody>
            <tr>
                <td>TokenName</td>
                <td>100%</td>
                <td>21000000</td>
            </tr>
        </tbody></table>
        """

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            # Call the command callback directly
            await check.callback(ctx)

            # Verify initial loading message
            ctx.send.assert_any_call("🔍 جاري فحص العملات الجديدة على doggy.market ...")

            # Verify Embed sent
            # Get all calls to send
            calls = ctx.send.call_args_list
            # The second call should have the embed
            self.assertEqual(len(calls), 2)
            args, kwargs = calls[1]
            self.assertIn('embed', kwargs)
            embed = kwargs['embed']

            self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة")
            self.assertEqual(embed.url, "https://doggy.market/token/TokenName")
            self.assertEqual(embed.color.value, 0x57F287)
            self.assertEqual(len(embed.fields), 3)
            self.assertEqual(embed.fields[0].name, "📛 الإسم")
            self.assertEqual(embed.fields[0].value, "`TokenName`")

            # Verify loading message deleted
            loading_msg.delete.assert_called_once()

    async def test_check_command_not_found(self):
        ctx = MagicMock()
        ctx.send = AsyncMock()
        loading_msg = AsyncMock()
        ctx.send.return_value = loading_msg

        html_content = "<html></html>"

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            await check.callback(ctx)

            # Verify initial loading message
            ctx.send.assert_any_call("🔍 جاري فحص العملات الجديدة على doggy.market ...")

            # Verify Error Embed
            calls = ctx.send.call_args_list
            self.assertEqual(len(calls), 2)
            args, kwargs = calls[1]
            self.assertIn('embed', kwargs)
            embed = kwargs['embed']

            self.assertEqual(embed.description, "❌ لم يتم العثور على أي عملة حالياً.")
            self.assertEqual(embed.color.value, 0xED4245)

            # Verify loading message deleted
            loading_msg.delete.assert_called_once()
