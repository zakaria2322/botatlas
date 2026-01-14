import unittest
from unittest.mock import MagicMock, patch, AsyncMock
from main import check
import discord

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    @patch('requests.get')
    async def test_check_found(self, mock_get):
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
        # Mock the message returned by ctx.send
        loading_msg = AsyncMock()
        ctx.send.return_value = loading_msg

        # Call the command callback directly
        await check.callback(ctx)

        # Verify initial loading message
        ctx.send.assert_called_with("🔍 جاري فحص العملات الجديدة على doggy.market ...")

        # Verify that edit was called with an Embed
        args, kwargs = loading_msg.edit.call_args
        self.assertIn('embed', kwargs)
        embed = kwargs['embed']
        self.assertIsInstance(embed, discord.Embed)
        self.assertEqual(embed.color.value, 0x00ff00)
        self.assertIn("MyToken", embed.title)

        # Check fields
        field_names = [f.name for f in embed.fields]
        self.assertIn("📛 الإسم", field_names)
        self.assertIn("🔢 Mint", field_names)
        self.assertIn("📦 الكمية", field_names)

    @patch('requests.get')
    async def test_check_not_found(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = "<html></html>"
        mock_get.return_value = mock_response

        ctx = AsyncMock()
        loading_msg = AsyncMock()
        ctx.send.return_value = loading_msg

        await check.callback(ctx)

        args, kwargs = loading_msg.edit.call_args
        self.assertIn('embed', kwargs)
        embed = kwargs['embed']
        self.assertEqual(embed.color.value, 0xff0000)
        self.assertIn("❌ لم يتم العثور على أي عملة حالياً.", embed.description)

    @patch('requests.get')
    async def test_check_error(self, mock_get):
        mock_get.side_effect = Exception("Network error")

        ctx = AsyncMock()
        loading_msg = AsyncMock()
        ctx.send.return_value = loading_msg

        await check.callback(ctx)

        args, kwargs = loading_msg.edit.call_args
        self.assertIn('embed', kwargs)
        embed = kwargs['embed']
        self.assertEqual(embed.color.value, 0xff0000)
        self.assertIn("⚠️ حدث خطأ أثناء جلب البيانات.", embed.description)

if __name__ == '__main__':
    unittest.main()
