import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import os

# Set dummy env vars
os.environ["DISCORD_TOKEN"] = "dummy_token"
os.environ["CHANNEL_NAME"] = "dummy_channel"

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        # Mock HTML response
        html_content = """
        <table><tbody>
            <tr>
                <td>TokenName</td>
                <td>100%</td>
                <td>21000000</td>
            </tr>
        </tbody></table>
        """

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            await check(ctx)

            # Verify initial loading embed
            self.assertTrue(ctx.send.called)
            # Check arguments (kwargs['embed'])
            # Since we are using real discord.Embed, we can check attributes
            call_kwargs = ctx.send.call_args.kwargs
            initial_embed = call_kwargs.get('embed')
            self.assertIsNotNone(initial_embed)
            self.assertIn("جاري فحص", initial_embed.title)

            # Verify result message via edit
            self.assertTrue(msg_mock.edit.called)
            edit_kwargs = msg_mock.edit.call_args.kwargs
            result_embed = edit_kwargs.get('embed')
            self.assertIsNotNone(result_embed)
            # Accessing fields of real Embed object
            self.assertEqual(result_embed.fields[0].value, "`TokenName`")
            self.assertEqual(result_embed.fields[1].value, "`100%`")
            self.assertEqual(result_embed.fields[2].value, "`21000000`")

    async def test_check_not_found(self):
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        # Mock HTML response with no rows
        html_content = "<table><tbody></tbody></table>"

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            await check(ctx)

            # Verify loading
            self.assertTrue(ctx.send.called)

            # Verify edit with error/not found
            self.assertTrue(msg_mock.edit.called)
            result_embed = msg_mock.edit.call_args.kwargs.get('embed')
            self.assertIn("لم يتم العثور", result_embed.title)

if __name__ == '__main__':
    unittest.main()
