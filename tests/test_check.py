
import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import discord
from discord.ext import commands
import sys
import os

# Add parent directory to path to import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        # Mock Context
        ctx = AsyncMock()
        # Mock the message returned by ctx.send
        msg = AsyncMock()
        ctx.send.return_value = msg

        # Mock requests.get
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = """
            <html>
                <body>
                    <table>
                        <tbody>
                            <tr>
                                <td> TEST_TOKEN </td>
                                <td> 100% </td>
                                <td> 21000000 </td>
                            </tr>
                        </tbody>
                    </table>
                </body>
            </html>
            """
            mock_get.return_value = mock_response

            # Run command
            await check(ctx)

            # Verify initial loading message
            ctx.send.assert_called_once()
            args, kwargs = ctx.send.call_args
            self.assertIn('embed', kwargs)
            loading_embed = kwargs['embed']
            self.assertEqual(loading_embed.color, discord.Color.blue())

            # Verify edit with success message
            msg.edit.assert_called_once()
            args, kwargs = msg.edit.call_args
            self.assertIn('embed', kwargs)
            result_embed = kwargs['embed']
            self.assertEqual(result_embed.color, discord.Color.green())

            # Check fields
            fields = {f.name: f.value for f in result_embed.fields}
            self.assertIn('الإسم', fields)
            self.assertIn('TEST_TOKEN', fields['الإسم'])

if __name__ == '__main__':
    unittest.main()
