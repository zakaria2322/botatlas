import unittest
from unittest.mock import AsyncMock, patch, MagicMock
from main import check
import discord

class TestBotCommands(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        ctx = AsyncMock()

        # Mock requests.get to return a valid HTML with a token
        with patch('requests.get') as mock_get:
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

            # Call the command callback directly
            await check.callback(ctx)

            # Verify the initial loading message was sent
            ctx.send.assert_any_call("🔍 جاري فحص العملات الجديدة على doggy.market ...")

            # Verify success embed
            # We check the arguments passed to send
            call_args = ctx.send.call_args_list
            # The last call should be the embed
            args, kwargs = call_args[-1]
            self.assertIn('embed', kwargs)
            embed = kwargs['embed']
            self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة")
            self.assertEqual(embed.description, "الرمز: `TestToken`")
            self.assertEqual(embed.color.value, 0x57F287)
            self.assertEqual(len(embed.fields), 3)
            self.assertEqual(embed.fields[0].name, "Mint")
            self.assertEqual(embed.fields[0].value, "`100%`")

    async def test_check_no_token(self):
        ctx = AsyncMock()

        # Mock requests.get to return HTML with no token row
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = "<html></html>"
            mock_get.return_value = mock_response

            await check.callback(ctx)

            # Verify error embed
            call_args = ctx.send.call_args_list
            args, kwargs = call_args[-1]
            self.assertIn('embed', kwargs)
            embed = kwargs['embed']
            self.assertEqual(embed.title, "❌ لم يتم العثور على أي عملة")
            self.assertEqual(embed.color.value, 0xED4245)

    async def test_check_error(self):
        ctx = AsyncMock()

        # Mock requests.get to raise an exception
        with patch('requests.get') as mock_get:
            mock_get.side_effect = Exception("Network error")

            await check.callback(ctx)

            # Verify exception embed
            call_args = ctx.send.call_args_list
            args, kwargs = call_args[-1]
            self.assertIn('embed', kwargs)
            embed = kwargs['embed']
            self.assertEqual(embed.title, "⚠️ خطأ")
            self.assertEqual(embed.color.value, 0xED4245)
