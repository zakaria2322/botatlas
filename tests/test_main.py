import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import main
import discord

class TestBotCommands(unittest.IsolatedAsyncioTestCase):
    @patch('main.requests.get')
    async def test_check_command_success(self, mock_get):
        # Mock the HTML response
        mock_response = MagicMock()
        mock_response.text = """
        <html>
            <table>
                <tbody>
                    <tr>
                        <td>TestToken</td>
                        <td>100%</td>
                        <td>1000000</td>
                    </tr>
                </tbody>
            </table>
        </html>
        """
        mock_get.return_value = mock_response

        # Mock the context
        ctx = AsyncMock()

        # Run the command
        await main.check(ctx)

        # Verify initial loading message
        ctx.send.assert_any_call("🔍 جاري فحص العملات الجديدة على doggy.market ...")

        # Verify success message is an Embed
        # We need to find the call with the embed
        calls = ctx.send.call_args_list
        found_embed = False
        for call in calls:
            kwargs = call.kwargs
            if 'embed' in kwargs:
                embed = kwargs['embed']
                self.assertIsInstance(embed, discord.Embed)
                self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة")
                self.assertEqual(embed.color.value, 0x57F287)

                # Verify fields
                self.assertEqual(embed.fields[0].name, "🔸 الإسم")
                self.assertEqual(embed.fields[0].value, "`TestToken`")
                self.assertEqual(embed.fields[1].name, "🔢 Mint")
                self.assertEqual(embed.fields[1].value, "`100%`")
                self.assertEqual(embed.fields[2].name, "📦 الكمية")
                self.assertEqual(embed.fields[2].value, "`1000000`")

                found_embed = True
                break

        self.assertTrue(found_embed, "Success embed was not sent")

    @patch('main.requests.get')
    async def test_check_command_not_found(self, mock_get):
        # Mock the HTML response with no rows
        mock_response = MagicMock()
        mock_response.text = """
        <html>
            <table>
                <tbody>
                </tbody>
            </table>
        </html>
        """
        mock_get.return_value = mock_response

        # Mock the context
        ctx = AsyncMock()

        # Run the command
        await main.check(ctx)

        # Verify not found message is an Embed
        calls = ctx.send.call_args_list
        found_embed = False
        for call in calls:
            kwargs = call.kwargs
            if 'embed' in kwargs:
                embed = kwargs['embed']
                self.assertIsInstance(embed, discord.Embed)
                self.assertEqual(embed.description, "❌ لم يتم العثور على أي عملة حالياً.")
                self.assertEqual(embed.color.value, 0xED4245)
                found_embed = True
                break

        self.assertTrue(found_embed, "Not found embed was not sent")

if __name__ == '__main__':
    unittest.main()
