import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import main
import discord

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    @patch('main.requests.get')
    async def test_check_found_token(self, mock_get):
        # Setup mock response
        mock_response = MagicMock()
        mock_response.text = """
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
        mock_get.return_value = mock_response

        # Setup mock context and message
        ctx = AsyncMock()
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        # Run command
        await main.check.callback(ctx)

        # Verify initial loading message
        ctx.send.assert_called_once()
        _, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        self.assertEqual(kwargs['embed'].title, "🔍 جاري الفحص")
        self.assertEqual(kwargs['embed'].color, discord.Color.blue())

        # Verify result message via edit
        mock_msg.edit.assert_called_once()
        _, kwargs = mock_msg.edit.call_args
        self.assertIn('embed', kwargs)
        result_embed = kwargs['embed']
        self.assertEqual(result_embed.title, "🆕 تم العثور على عملة جديدة")
        self.assertEqual(result_embed.color, discord.Color.green())

        # Check fields
        self.assertEqual(result_embed.fields[0].name, "الإسم")
        self.assertEqual(result_embed.fields[0].value, "`MyToken`")
        self.assertEqual(result_embed.fields[1].name, "Mint")
        self.assertEqual(result_embed.fields[1].value, "`100%`")
        self.assertEqual(result_embed.fields[2].name, "الكمية")
        self.assertEqual(result_embed.fields[2].value, "`21000000`")

    @patch('main.requests.get')
    async def test_check_no_token(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = "<html></html>"
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        await main.check.callback(ctx)

        # Verify initial loading message
        ctx.send.assert_called_once()
        _, kwargs = ctx.send.call_args
        self.assertEqual(kwargs['embed'].title, "🔍 جاري الفحص")

        # Verify result message via edit
        mock_msg.edit.assert_called_once()
        _, kwargs = mock_msg.edit.call_args
        result_embed = kwargs['embed']
        self.assertEqual(result_embed.title, "❌ لم يتم العثور")
        self.assertEqual(result_embed.color, discord.Color.red())
