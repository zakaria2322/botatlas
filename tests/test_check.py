import unittest
from unittest.mock import AsyncMock, Mock, patch
from main import bot, check
import discord

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        # Mock Context
        ctx = AsyncMock()

        # Mock HTML response
        html_content = """
        <html>
            <body>
                <table>
                    <tbody>
                        <tr>
                            <td>TEST_TOKEN</td>
                            <td>100%</td>
                            <td>1,000,000</td>
                        </tr>
                    </tbody>
                </table>
            </body>
        </html>
        """

        # Patch requests.get to return our mock response
        with patch('requests.get') as mock_get:
            mock_response = Mock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            # Call the command callback directly
            await check.callback(ctx)

            # Verify initial loading message
            ctx.send.assert_any_call("🔍 جاري فحص العملات الجديدة على doggy.market ...")

            # Verify that ctx.send was called with an embed
            calls = ctx.send.call_args_list
            embed_call = None
            for call in calls:
                if 'embed' in call.kwargs:
                    embed_call = call
                    break

            self.assertIsNotNone(embed_call, "ctx.send should be called with an embed")

            # Check Embed content
            embed = embed_call.kwargs['embed']
            self.assertIsInstance(embed, discord.Embed)
            self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة")
            self.assertEqual(embed.color.value, 0x00ff00)  # Green

            # Check fields
            fields = {f.name: f.value for f in embed.fields}
            self.assertEqual(fields['الإسم'], "TEST_TOKEN")
            self.assertEqual(fields['Mint'], "100%")
            self.assertEqual(fields['الكمية'], "1,000,000")

            # Check URL
            self.assertIn("doggy.market/token/TEST_TOKEN", embed.url)

    async def test_check_not_found(self):
        ctx = AsyncMock()
        html_content = "<html><body></body></html>" # No table

        with patch('requests.get') as mock_get:
            mock_response = Mock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            await check.callback(ctx)

            calls = ctx.send.call_args_list
            embed_call = None
            for call in calls:
                if 'embed' in call.kwargs:
                    embed_call = call
                    break

            self.assertIsNotNone(embed_call)
            embed = embed_call.kwargs['embed']
            self.assertEqual(embed.title, "❌ لم يتم العثور على أي عملة حالياً")
            self.assertEqual(embed.color.value, 0xff0000) # Red

    async def test_check_error(self):
        ctx = AsyncMock()

        with patch('requests.get') as mock_get:
            mock_get.side_effect = Exception("Connection error")

            await check.callback(ctx)

            calls = ctx.send.call_args_list
            embed_call = None
            for call in calls:
                if 'embed' in call.kwargs:
                    embed_call = call
                    break

            self.assertIsNotNone(embed_call)
            embed = embed_call.kwargs['embed']
            self.assertEqual(embed.title, "⚠️ حدث خطأ أثناء جلب البيانات")
            self.assertIn("يرجى المحاولة مرة أخرى لاحقاً", embed.description)
            self.assertEqual(embed.color.value, 0xff0000) # Red

if __name__ == '__main__':
    unittest.main()
