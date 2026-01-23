import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import sys
import os
import discord

# Add root to path so we can import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        # Mock requests.get response
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = """
            <table><tbody><tr>
                <td>TokenName</td>
                <td>100%</td>
                <td>21000000</td>
            </tr></tbody></table>
            """
            mock_get.return_value = mock_response

            # Execute the command callback directly
            await check.callback(ctx)

            # Verify initial loading message
            ctx.send.assert_called_once()
            call_args = ctx.send.call_args
            self.assertIn('embed', call_args.kwargs)
            loading_embed = call_args.kwargs['embed']
            self.assertEqual(loading_embed.title, "🔍 جاري الفحص")
            self.assertEqual(loading_embed.color.value, discord.Color.blue().value)

            # Verify result message update
            msg_mock.edit.assert_called_once()
            edit_args = msg_mock.edit.call_args
            self.assertIn('embed', edit_args.kwargs)
            result_embed = edit_args.kwargs['embed']
            self.assertEqual(result_embed.title, "🆕 تم العثور على عملة جديدة")
            self.assertEqual(result_embed.color.value, discord.Color.green().value)

            # Check fields
            fields = {f.name: f.value for f in result_embed.fields}
            self.assertEqual(fields["الإسم"], "`TokenName`")
            self.assertEqual(fields["Mint"], "`100%`")
            self.assertEqual(fields["الكمية"], "`21000000`")

if __name__ == '__main__':
    unittest.main()
