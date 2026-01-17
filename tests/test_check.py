import unittest
from unittest.mock import AsyncMock, patch, MagicMock
from main import check, bot
import discord

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        # Mock Context
        ctx = AsyncMock()
        # Mock the loading message
        loading_msg = AsyncMock()
        ctx.send.return_value = loading_msg

        # Mock requests.get response
        with patch('requests.get') as mock_get:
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

            # Call the function directly
            await check.callback(ctx)

            # Verification
            # It sends one message (loading)
            ctx.send.assert_called_once()

            # Then edits it
            loading_msg.edit.assert_called_once()
            _, kwargs = loading_msg.edit.call_args

            self.assertIn('embed', kwargs)
            embed = kwargs['embed']
            self.assertIsInstance(embed, discord.Embed)
            self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة")
            self.assertEqual(embed.color.value, 0x00ff00)

            # Check fields
            fields = {f.name: f.value for f in embed.fields}
            self.assertIn("🔸 الإسم", fields)
            self.assertIn("`TokenName`", fields["🔸 الإسم"])

    async def test_check_failure(self):
        ctx = AsyncMock()
        loading_msg = AsyncMock()
        ctx.send.return_value = loading_msg

        with patch('requests.get', side_effect=Exception("Connection error")):
            await check.callback(ctx)

            loading_msg.edit.assert_called_once()
            _, kwargs = loading_msg.edit.call_args
            embed = kwargs['embed']
            self.assertEqual(embed.title, "⚠️ حدث خطأ أثناء جلب البيانات")
            self.assertEqual(embed.color.value, 0xff0000)

if __name__ == '__main__':
    unittest.main()
