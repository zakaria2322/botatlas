import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import sys
import os
import discord

# Add parent directory to path so we can import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        # Mock Context
        ctx = AsyncMock()

        # Mock requests.get
        with patch('requests.get') as mock_get:
            # Create a mock response
            mock_response = MagicMock()
            mock_response.status_code = 200

            html_content = """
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
            mock_response.text = html_content
            mock_get.return_value = mock_response

            # Call the command callback
            await check.callback(ctx)

            # Assertions
            # We expect two calls to send.
            self.assertEqual(ctx.send.call_count, 2)

            # Verify the second call arguments (the result)
            args, kwargs = ctx.send.call_args

            # Should use keyword argument 'embed'
            self.assertIn('embed', kwargs)
            embed = kwargs['embed']

            self.assertIsInstance(embed, discord.Embed)
            self.assertIn("TEST_TOKEN", embed.title)
            self.assertEqual(embed.url, "https://doggy.market/token/TEST_TOKEN")
            self.assertEqual(embed.color, discord.Color.green())

            # Check fields
            self.assertEqual(len(embed.fields), 2)
            # Mint
            self.assertIn("100%", embed.fields[0].value)
            # Supply
            self.assertIn("21000000", embed.fields[1].value)

    async def test_check_not_found(self):
         # Mock Context
        ctx = AsyncMock()

        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            # Empty table or no matching elements
            mock_response.text = "<html><body></body></html>"
            mock_get.return_value = mock_response

            await check.callback(ctx)

            self.assertEqual(ctx.send.call_count, 2)
            args, kwargs = ctx.send.call_args

            self.assertIn('embed', kwargs)
            embed = kwargs['embed']
            self.assertEqual(embed.color, discord.Color.red())
            self.assertIn("لم يتم العثور", embed.title)

if __name__ == '__main__':
    unittest.main()
