import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import discord
from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success_loading_pattern(self):
        """Test the new Loading -> Edit pattern with Embed."""
        ctx = AsyncMock()

        # Mock the return value of ctx.send to be a message object that can be edited
        mock_message = AsyncMock()
        ctx.send.return_value = mock_message

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = """
            <table><tbody>
                <tr>
                    <td>MyToken</td>
                    <td>50%</td>
                    <td>1000</td>
                </tr>
            </tbody></table>
            """
            mock_get.return_value = mock_response

            # Invoke the command callback directly
            await check.callback(ctx)

            # Assertions
            # 1. First message (loading)
            ctx.send.assert_called_once()
            args, _ = ctx.send.call_args
            self.assertIn("جاري فحص العملات", args[0])

            # 2. Message edit (result)
            mock_message.edit.assert_called_once()
            _, kwargs = mock_message.edit.call_args

            # Verify content is cleared and embed is passed
            self.assertIsNone(kwargs.get('content'))
            self.assertIsInstance(kwargs.get('embed'), discord.Embed)

            embed = kwargs['embed']
            self.assertEqual(embed.title, "🆕 عملة جديدة مكتشفة")
            self.assertEqual(embed.color.value, 0x00ff00)

            # Verify fields
            fields = {f.name: f.value for f in embed.fields}
            self.assertIn("MyToken", fields["📛 الإسم"])
            self.assertIn("50%", fields["🔢 Mint"])

if __name__ == '__main__':
    unittest.main()
