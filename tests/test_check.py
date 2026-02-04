import unittest
from unittest.mock import AsyncMock, patch
import sys
import os
import discord

# Ensure we can import main
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import main

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_found(self):
        ctx = AsyncMock()
        # Mock the message object returned by ctx.send
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        html_content = """
        <html>
            <table>
                <tbody>
                    <tr>
                        <td>MyToken</td>
                        <td>100% Minted</td>
                        <td>21000000</td>
                    </tr>
                </tbody>
            </table>
        </html>
        """

        with patch('main.requests.get') as mock_get:
            mock_get.return_value.text = html_content
            mock_get.return_value.status_code = 200

            await main.check.callback(ctx)

            # Verify ctx.send called once with loading embed
            self.assertEqual(ctx.send.call_count, 1)
            # Check args for first call (embed=...)
            _, kwargs = ctx.send.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].color, discord.Color.blue())

            # Verify msg.edit called once with result embed
            self.assertEqual(msg_mock.edit.call_count, 1)
            _, kwargs = msg_mock.edit.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].color, discord.Color.green())
            # Verify fields
            fields = kwargs['embed'].fields
            self.assertEqual(fields[0].value, "`MyToken`")

    async def test_check_empty(self):
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        html_content = "<html><table><tbody></tbody></table></html>"

        with patch('main.requests.get') as mock_get:
            mock_get.return_value.text = html_content

            await main.check.callback(ctx)

            # Send loading
            self.assertEqual(ctx.send.call_count, 1)

            # Edit with error/empty
            self.assertEqual(msg_mock.edit.call_count, 1)
            _, kwargs = msg_mock.edit.call_args
            self.assertEqual(kwargs['embed'].color, discord.Color.red())
