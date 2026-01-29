import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import discord
from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    @patch('main.requests.get')
    async def test_check_success(self, mock_get):
        # Mock response from doggy.market
        mock_response = MagicMock()
        mock_response.text = """
        <html>
        <table><tbody>
            <tr>
                <td>TokenName</td>
                <td>MintInfo</td>
                <td>TotalSupply</td>
            </tr>
        </tbody></table>
        </html>
        """
        mock_get.return_value = mock_response

        # Mock Context
        ctx = MagicMock()
        ctx.send = AsyncMock()
        # Mock the message returned by ctx.send
        msg = AsyncMock()
        ctx.send.return_value = msg

        # Run the command
        await check(ctx)

        # Verify initial loading message sent with Embed
        ctx.send.assert_called_once()
        args, kwargs = ctx.send.call_args
        self.assertIn('embed', kwargs)
        self.assertEqual(kwargs['embed'].title, "🔍 جاري الفحص")
        self.assertEqual(kwargs['embed'].color, discord.Color.blue())

        # Verify success message edited with Embed
        msg.edit.assert_called_once()
        args, kwargs = msg.edit.call_args
        self.assertIn('embed', kwargs)
        self.assertEqual(kwargs['embed'].title, "🆕 تم العثور على عملة جديدة")
        self.assertEqual(kwargs['embed'].color, discord.Color.green())

        fields = kwargs['embed'].fields
        self.assertEqual(fields[0].value, "TokenName")
        self.assertEqual(fields[1].value, "MintInfo")

    @patch('main.requests.get')
    async def test_check_failure_no_token(self, mock_get):
        # Mock response with no tokens
        mock_response = MagicMock()
        mock_response.text = "<html></html>"
        mock_get.return_value = mock_response

        ctx = MagicMock()
        ctx.send = AsyncMock()
        msg = AsyncMock()
        ctx.send.return_value = msg

        await check(ctx)

        # Verify loading
        ctx.send.assert_called_once()

        # Verify failure edit
        msg.edit.assert_called_once()
        args, kwargs = msg.edit.call_args
        self.assertIn('embed', kwargs)
        self.assertEqual(kwargs['embed'].title, "❌ نتيجة الفحص")
        self.assertEqual(kwargs['embed'].color, discord.Color.red())

if __name__ == '__main__':
    unittest.main()
