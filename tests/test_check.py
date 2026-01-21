import unittest
from unittest.mock import AsyncMock, patch, MagicMock, ANY
from main import check, bot
import discord

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        # Mock Context
        ctx = MagicMock()
        ctx.send = AsyncMock()
        # Mock the message returned by ctx.send
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock
        msg_mock.edit = AsyncMock()

        # Mock requests.get
        with patch("requests.get") as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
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

            # Call the command
            await check.callback(ctx)

            # Verification
            # 1. Verify initial loading embed
            ctx.send.assert_called_once()
            args, kwargs = ctx.send.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].description, "🔍 جاري فحص العملات الجديدة على doggy.market ...")
            self.assertEqual(kwargs['embed'].color, discord.Color.blue())

            # 2. Verify success embed update
            msg_mock.edit.assert_called_once()
            args, kwargs = msg_mock.edit.call_args
            self.assertIn('embed', kwargs)
            success_embed = kwargs['embed']
            self.assertEqual(success_embed.title, "🆕 تم العثور على عملة جديدة")
            self.assertEqual(success_embed.color, discord.Color.green())

            # Check fields
            fields = {f.name: f.value for f in success_embed.fields}
            self.assertEqual(fields['الاسم'], "`MyToken`")
            self.assertEqual(fields['Mint'], "`100%`")
            self.assertEqual(fields['الكمية'], "`21000000`")

    async def test_check_not_found(self):
        ctx = MagicMock()
        ctx.send = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock
        msg_mock.edit = AsyncMock()

        with patch("requests.get") as mock_get:
            mock_response = MagicMock()
            mock_response.text = "<html><body><table><tbody></tbody></table></body></html>"
            mock_get.return_value = mock_response

            await check.callback(ctx)

            msg_mock.edit.assert_called_once()
            args, kwargs = msg_mock.edit.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].description, "❌ لم يتم العثور على أي عملة حالياً.")
            self.assertEqual(kwargs['embed'].color, discord.Color.red())

    async def test_check_error(self):
        ctx = MagicMock()
        ctx.send = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock
        msg_mock.edit = AsyncMock()

        with patch("requests.get") as mock_get:
            mock_get.side_effect = Exception("Network Error")

            await check.callback(ctx)

            msg_mock.edit.assert_called_once()
            args, kwargs = msg_mock.edit.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].description, "⚠️ حدث خطأ أثناء جلب البيانات.")
            self.assertEqual(kwargs['embed'].color, discord.Color.red())

if __name__ == "__main__":
    unittest.main()
