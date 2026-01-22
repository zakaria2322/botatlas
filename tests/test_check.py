import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import discord
from discord.ext import commands
import sys
import os

# Add parent directory to path so we can import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_command_success(self):
        # Mock Context
        ctx = AsyncMock()
        # Mock the message returned by ctx.send
        msg = AsyncMock()
        ctx.send.return_value = msg

        # Mock requests.get
        with patch("requests.get") as mock_get:
            mock_response = MagicMock()
            mock_response.text = """
            <html>
                <body>
                    <table>
                        <tbody>
                            <tr>
                                <td>FirstToken</td>
                                <td>100%</td>
                                <td>21000000</td>
                            </tr>
                            <tr>
                                <td>SecondToken</td>
                                <td>50%</td>
                                <td>10000000</td>
                            </tr>
                        </tbody>
                    </table>
                </body>
            </html>
            """
            mock_get.return_value = mock_response

            # Call the command callback directly
            await check.callback(ctx)

            # Verify loading embed was sent
            args, kwargs = ctx.send.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].title, "🔍 جاري الفحص...")

            # Verify result embed was edited into the message
            # Should be called exactly once for the first token
            self.assertEqual(msg.edit.call_count, 1)

            args, kwargs = msg.edit.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].title, "🆕 تم العثور على عملة جديدة!")
            fields = kwargs['embed'].fields
            self.assertEqual(fields[0].value, "`FirstToken`")

if __name__ == "__main__":
    unittest.main()
