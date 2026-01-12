
import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import main
from main import check
import discord

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_command_success(self):
        ctx = AsyncMock()
        loading_message = AsyncMock()
        ctx.send.return_value = loading_message

        # Mock requests.get
        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = """
            <html>
                <body>
                    <table>
                        <tbody>
                            <tr>
                                <td>MyToken</td>
                                <td>100%</td>
                                <td>1000000</td>
                            </tr>
                        </tbody>
                    </table>
                </body>
            </html>
            """
            mock_get.return_value = mock_response

            # Run the command
            await check.callback(ctx)

            # Verify calls
            ctx.send.assert_called_once()
            loading_message.edit.assert_called_once()
            _, kwargs = loading_message.edit.call_args
            self.assertIsInstance(kwargs.get('embed'), discord.Embed)
            self.assertEqual(kwargs['embed'].title, "🆕 عملة جديدة تم العثور عليها!")

    async def test_check_command_not_found(self):
        ctx = AsyncMock()
        loading_message = AsyncMock()
        ctx.send.return_value = loading_message

        # Mock requests.get with HTML that has no tokens
        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = "<html><body><p>No table here</p></body></html>"
            mock_get.return_value = mock_response

            # Run the command
            await check.callback(ctx)

            # Verify calls
            ctx.send.assert_called_once()
            loading_message.edit.assert_called_once()
            _, kwargs = loading_message.edit.call_args
            self.assertIsInstance(kwargs.get('embed'), discord.Embed)
            self.assertEqual(kwargs['embed'].description, "❌ لم يتم العثور على أي عملة حالياً.")
            self.assertEqual(kwargs['embed'].color.value, 0xED4245)

    async def test_check_command_error(self):
        ctx = AsyncMock()
        loading_message = AsyncMock()
        ctx.send.return_value = loading_message

        # Mock requests.get to raise exception
        with patch('main.requests.get', side_effect=Exception("Network error")):
            await check.callback(ctx)

            # Verify calls
            ctx.send.assert_called_once()
            loading_message.edit.assert_called_once()
            _, kwargs = loading_message.edit.call_args
            self.assertIsInstance(kwargs.get('embed'), discord.Embed)
            self.assertEqual(kwargs['embed'].description, "⚠️ حدث خطأ أثناء جلب البيانات.")
            self.assertEqual(kwargs['embed'].color.value, 0xED4245)

if __name__ == '__main__':
    unittest.main()
