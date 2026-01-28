import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import sys
import os
import discord

# Add root directory to sys.path so we can import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success_embed(self):
        # Mock Context
        ctx = AsyncMock()

        # Mock the message object returned by ctx.send
        mock_msg = AsyncMock()
        ctx.send.return_value = mock_msg

        # Mock HTML response
        html_content = """
        <table><tbody>
            <tr>
                <td>TOKEN1</td>
                <td>100%</td>
                <td>21000000</td>
            </tr>
        </tbody></table>
        """

        with patch('requests.get') as mock_get:
            mock_get.return_value.text = html_content
            mock_get.return_value.status_code = 200

            # Call the command callback directly
            await check.callback(ctx)

            # Verify initial loading embed
            # ctx.send(embed=loading_embed)
            self.assertTrue(ctx.send.called)
            call_args = ctx.send.call_args
            # call_args[1] is kwargs, we expect 'embed' key
            sent_embed = call_args[1].get('embed')
            self.assertIsNotNone(sent_embed)
            self.assertEqual(sent_embed.color, discord.Color.blue())

            # Verify result embed edit
            # msg.edit(content=None, embed=embed)
            self.assertTrue(mock_msg.edit.called)
            edit_args = mock_msg.edit.call_args
            final_embed = edit_args[1].get('embed')
            self.assertIsNotNone(final_embed)
            self.assertEqual(final_embed.color, discord.Color.green())
            self.assertEqual(final_embed.title, "🆕 تم العثور على عملة جديدة")

            # Verify fields
            fields = {f.name: f.value for f in final_embed.fields}
            self.assertIn("الإسم", fields)
            self.assertIn("`TOKEN1`", fields["الإسم"])

if __name__ == '__main__':
    unittest.main()
