import unittest
from unittest.mock import AsyncMock, patch, MagicMock
from main import check
import discord

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    @patch('main.requests.get')
    async def test_check_success(self, mock_get):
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
        mock_response = MagicMock()
        mock_response.text = html_content
        mock_get.return_value = mock_response

        # Mock Context and Message
        ctx = AsyncMock()
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        # Run command
        await check(ctx)

        # Verify initial loading embed
        self.assertTrue(ctx.send.called)
        initial_call_args = ctx.send.call_args
        initial_embed = initial_call_args.kwargs.get('embed')

        self.assertIsInstance(initial_embed, discord.Embed)
        self.assertEqual(initial_embed.title, "🔍 جاري الفحص...")
        self.assertEqual(initial_embed.color, discord.Color.blue())

        # Verify edit call on message
        self.assertTrue(mock_msg.edit.called)
        edit_call_args = mock_msg.edit.call_args
        result_embed = edit_call_args.kwargs.get('embed')

        self.assertIsInstance(result_embed, discord.Embed)
        self.assertEqual(result_embed.title, "🆕 تم العثور على عملة جديدة!")
        self.assertEqual(result_embed.color, discord.Color.green())

        # Verify fields
        fields = {f.name: f.value for f in result_embed.fields}
        self.assertEqual(fields["🔸 الإسم"], "`TestToken`")
        self.assertEqual(fields["🔢 Mint"], "`100%`")
        self.assertEqual(fields["📦 الكمية"], "`21000000`")

    @patch('main.requests.get')
    async def test_check_not_found(self, mock_get):
        # Mock HTML response with no tokens
        html_content = "<html><body><table><tbody></tbody></table></body></html>"
        mock_response = MagicMock()
        mock_response.text = html_content
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        await check(ctx)

        # Verify edit with error embed
        self.assertTrue(mock_msg.edit.called)
        edit_call_args = mock_msg.edit.call_args
        result_embed = edit_call_args.kwargs.get('embed')

        self.assertIsInstance(result_embed, discord.Embed)
        self.assertEqual(result_embed.title, "❌ لم يتم العثور على أي عملة")
        self.assertEqual(result_embed.color, discord.Color.red())
