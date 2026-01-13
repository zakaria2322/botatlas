import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import main
from bs4 import BeautifulSoup
import discord

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        # Mock ctx
        ctx = AsyncMock()
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg # ctx.send returns a message object

        # Mock requests.get
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            html_content = """
            <html>
                <body>
                    <table>
                        <tbody>
                            <tr>
                                <td> MyToken </td>
                                <td> 100% </td>
                                <td> 21000000 </td>
                            </tr>
                        </tbody>
                    </table>
                </body>
            </html>
            """
            mock_response.text = html_content
            mock_get.return_value = mock_response

            await main.check.callback(ctx)

            # Verification
            # 1. "Loading" message sent
            ctx.send.assert_called_once()
            args, _ = ctx.send.call_args
            self.assertIn("جاري فحص العملات", args[0])

            # 2. Message edited with Embed
            mock_msg.edit.assert_called_once()
            _, kwargs = mock_msg.edit.call_args
            self.assertIsNone(kwargs.get('content')) # Content should be cleared
            self.assertIn('embed', kwargs)

            embed = kwargs['embed']
            self.assertIsInstance(embed, discord.Embed)
            self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة")

            # Check fields
            fields = {f.name: f.value for f in embed.fields}
            self.assertIn("MyToken", fields["📛 الإسم"])
            self.assertIn("100%", fields["🔢 Mint"])
            self.assertIn("21000000", fields["📦 الكمية"])

    async def test_check_not_found(self):
         # Mock ctx
        ctx = AsyncMock()
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        # Mock requests.get
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            html_content = "<html><body><table><tbody></tbody></table></body></html>"
            mock_response.text = html_content
            mock_get.return_value = mock_response

            await main.check.callback(ctx)

            mock_msg.edit.assert_called_once()
            _, kwargs = mock_msg.edit.call_args
            embed = kwargs['embed']
            self.assertIn("لم يتم العثور على أي عملة", embed.title)
            self.assertEqual(embed.color.value, 0xED4245) # Red

if __name__ == '__main__':
    unittest.main()
