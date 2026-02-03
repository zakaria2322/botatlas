import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import sys
import os
import discord

# Add parent directory to path to import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        # Mock ctx
        ctx = AsyncMock()
        # Mock the message returned by ctx.send
        msg = AsyncMock()
        ctx.send.return_value = msg

        # Mock HTML response
        html_content = """
        <html>
            <table>
                <tbody>
                    <tr>
                        <td>TestToken</td>
                        <td>MintInfo</td>
                        <td>1000</td>
                    </tr>
                </tbody>
            </table>
        </html>
        """

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            # Call the check command
            await main.check.callback(ctx)

            # Verify initial loading embed
            ctx.send.assert_called_once()
            args, kwargs = ctx.send.call_args
            self.assertIn('embed', kwargs)
            loading_embed = kwargs['embed']
            self.assertEqual(loading_embed.title, "🔍 جاري الفحص...")
            self.assertEqual(loading_embed.color, discord.Color.blue())

            # Verify result embed (msg.edit)
            msg.edit.assert_called_once()
            args, kwargs = msg.edit.call_args
            self.assertIn('embed', kwargs)
            result_embed = kwargs['embed']
            self.assertEqual(result_embed.title, "🚀 عملة جديدة متاحة!")
            self.assertEqual(result_embed.color, discord.Color.green())

            # Check fields
            fields = {f.name: f.value for f in result_embed.fields}
            self.assertEqual(fields["الاسم"], "`TestToken`")
            self.assertEqual(fields["معلومات الصك"], "`MintInfo`")
            self.assertEqual(fields["الكمية الكلية"], "`1000`")

    async def test_check_not_found(self):
        ctx = AsyncMock()
        msg = AsyncMock()
        ctx.send.return_value = msg

        # Mock HTML response with no token
        html_content = "<html><table><tbody></tbody></table></html>"

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = html_content
            mock_get.return_value = mock_response

            await main.check.callback(ctx)

            # Verify not found embed
            msg.edit.assert_called_once()
            args, kwargs = msg.edit.call_args
            result_embed = kwargs['embed']
            self.assertEqual(result_embed.title, "❌ لم يتم العثور على أي عملة")
            self.assertEqual(result_embed.color, discord.Color.red())

    async def test_check_error(self):
        ctx = AsyncMock()
        msg = AsyncMock()
        ctx.send.return_value = msg

        with patch('main.requests.get') as mock_get:
            mock_get.side_effect = Exception("Network Error")

            await main.check.callback(ctx)

            # Verify error embed
            msg.edit.assert_called_once()
            args, kwargs = msg.edit.call_args
            result_embed = kwargs['embed']
            self.assertEqual(result_embed.title, "⚠️ حدث خطأ")
            self.assertEqual(result_embed.description, "حدث خطأ أثناء جلب البيانات.")
            self.assertEqual(result_embed.color, discord.Color.red())

if __name__ == '__main__':
    unittest.main()
