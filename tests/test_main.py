import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import discord
from discord.ext import commands
from main import check, fetch_new_token, bot, testnewtoken

class TestBotCommands(unittest.IsolatedAsyncioTestCase):

    async def test_check_command_success(self):
        # Mock the context
        ctx = AsyncMock()

        # Mock requests.get
        with patch('requests.get') as mock_get:
            # Create a fake HTML response
            fake_html = """
            <html>
                <body>
                    <table>
                        <tbody>
                            <tr>
                                <td>TokenName</td>
                                <td>100%</td>
                                <td>1000000</td>
                            </tr>
                        </tbody>
                    </table>
                </body>
            </html>
            """
            mock_response = MagicMock()
            mock_response.text = fake_html
            mock_get.return_value = mock_response

            # Call the command
            await check(ctx)

            # Verification
            # It should verify that "Checking..." was sent
            # And then the result
            self.assertEqual(ctx.send.call_count, 2)

            # Check the content of the second call
            args, kwargs = ctx.send.call_args_list[1]

            # Now we expect an embed!
            self.assertIsNotNone(kwargs.get('embed'))
            embed = kwargs.get('embed')

            self.assertEqual(embed.title, "🆕 تم العثور على عملة جديدة!")
            self.assertEqual(embed.color.value, 0x00FF00)

            # Check fields
            self.assertEqual(embed.fields[0].name, "🔸 الإسم")
            self.assertIn("TokenName", embed.fields[0].value)

            self.assertEqual(embed.fields[1].name, "🔢 Mint")
            self.assertIn("100%", embed.fields[1].value)

            self.assertEqual(embed.fields[2].name, "📦 الكمية")
            self.assertIn("1000000", embed.fields[2].value)

    async def test_check_command_no_token(self):
        ctx = AsyncMock()
        with patch('requests.get') as mock_get:
            fake_html = "<html><body><table><tbody></tbody></table></body></html>"
            mock_response = MagicMock()
            mock_response.text = fake_html
            mock_get.return_value = mock_response

            await check(ctx)

            self.assertEqual(ctx.send.call_count, 2)

            # Expecting embed with error message
            args, kwargs = ctx.send.call_args_list[1]
            embed = kwargs.get('embed')
            self.assertIsNotNone(embed)
            self.assertIn("لم يتم العثور على أي عملة", embed.description)
            self.assertEqual(embed.color.value, 0xFF0000)

    async def test_testnewtoken_command(self):
        ctx = AsyncMock()
        await testnewtoken(ctx)

        self.assertEqual(ctx.send.call_count, 1)
        args, kwargs = ctx.send.call_args_list[0]
        embed = kwargs.get('embed')

        self.assertIsNotNone(embed)
        self.assertEqual(embed.title, "🚀 عملة جديدة ظهرت على DRC-20!")
        self.assertEqual(embed.color.value, 0xFFA500)
        self.assertEqual(embed.fields[0].value, "`TEST123`")

if __name__ == '__main__':
    unittest.main()
