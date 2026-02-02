import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import sys
import os
import discord

# Ensure we can import main
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):

    @patch('main.requests.get')
    async def test_check_success(self, mock_get):
        # Mock Response
        mock_response = MagicMock()
        mock_response.text = """
        <html>
            <table>
                <tbody>
                    <tr>
                        <td>TestToken</td>
                        <td>100%</td>
                        <td>21000000</td>
                    </tr>
                </tbody>
            </table>
        </html>
        """
        mock_get.return_value = mock_response

        # Mock Context
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        # Call command callback directly to avoid dispatch logic
        await check.callback(ctx)

        # Verify initial loading message
        ctx.send.assert_called_once_with("🔍 جاري فحص العملات الجديدة على doggy.market ...")

        # Verify edit was called
        self.assertTrue(msg_mock.edit.called)
        kwargs = msg_mock.edit.call_args.kwargs

        # Check if content was cleared
        self.assertIsNone(kwargs.get('content'))

        # Check Embed
        embed = kwargs.get('embed')
        self.assertIsNotNone(embed)
        self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة")
        self.assertEqual(embed.color, discord.Color.green())

        # Check fields
        self.assertEqual(len(embed.fields), 3)
        self.assertEqual(embed.fields[0].name, "🔸 الإسم")
        self.assertEqual(embed.fields[0].value, "TestToken")
        self.assertEqual(embed.fields[1].name, "🔢 Mint")
        self.assertEqual(embed.fields[1].value, "100%")
        self.assertEqual(embed.fields[2].name, "📦 الكمية")
        self.assertEqual(embed.fields[2].value, "21000000")

    @patch('main.requests.get')
    async def test_check_no_token(self, mock_get):
        # Mock Response with empty table
        mock_response = MagicMock()
        mock_response.text = "<html><table><tbody></tbody></table></html>"
        mock_get.return_value = mock_response

        # Mock Context
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        # Call command
        await check.callback(ctx)

        ctx.send.assert_called_once_with("🔍 جاري فحص العملات الجديدة على doggy.market ...")

        # Verify edit
        self.assertTrue(msg_mock.edit.called)
        kwargs = msg_mock.edit.call_args.kwargs
        embed = kwargs.get('embed')
        self.assertIsNotNone(embed)
        self.assertEqual(embed.title, "❌ لم يتم العثور على أي عملة")
        self.assertEqual(embed.color, discord.Color.red())
        self.assertIn("لا توجد بيانات حالياً", embed.description)

    @patch('main.requests.get')
    async def test_check_error(self, mock_get):
        # Mock Exception
        mock_get.side_effect = Exception("Network error")

        # Mock Context
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        # Call command
        await check.callback(ctx)

        ctx.send.assert_called_once_with("🔍 جاري فحص العملات الجديدة على doggy.market ...")

        # Verify edit
        self.assertTrue(msg_mock.edit.called)
        kwargs = msg_mock.edit.call_args.kwargs
        embed = kwargs.get('embed')
        self.assertIsNotNone(embed)
        self.assertEqual(embed.title, "⚠️ حدث خطأ")
        self.assertEqual(embed.color, discord.Color.red())
        self.assertIn("حدث مشكلة أثناء جلب البيانات", embed.description)

if __name__ == '__main__':
    unittest.main()
