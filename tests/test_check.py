import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import sys
import os

# Ensure we can import from the root directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import check

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        # HTML mirroring the structure in main.py:
        # soup.select_one("table tbody tr") -> then find_all("td")
        html_content = """
        <html>
        <table><tbody>
        <tr>
            <td>MyToken</td>
            <td>100% Minted</td>
            <td>21,000,000</td>
        </tr>
        </tbody></table>
        </html>
        """

        with patch('requests.get') as mock_get:
            mock_get.return_value.text = html_content
            mock_get.return_value.status_code = 200

            await check.callback(ctx)

            # 1. Initial Loading Message (Embed)
            # Verify call args for ctx.send
            args, kwargs = ctx.send.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].title, "🔍 جاري الفحص...")

            # 2. Success Message (Edit with Embed)
            # Verify call args for msg.edit
            args, kwargs = msg_mock.edit.call_args
            self.assertIn('embed', kwargs)
            success_embed = kwargs['embed']
            self.assertEqual(success_embed.title, "🆕 تم العثور على عملة جديدة")
            self.assertEqual(success_embed.fields[0].value, "`MyToken`")

    async def test_check_empty(self):
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        html_content = "<html><table><tbody></tbody></table></html>"

        with patch('requests.get') as mock_get:
            mock_get.return_value.text = html_content
            mock_get.return_value.status_code = 200

            await check.callback(ctx)

            # Check for error/empty embed update
            args, kwargs = msg_mock.edit.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].title, "❌ لم يتم العثور على أي عملة حالياً")

    async def test_check_error(self):
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        with patch('requests.get') as mock_get:
            mock_get.side_effect = Exception("Network Error")

            await check.callback(ctx)

            # Check for error embed update
            args, kwargs = msg_mock.edit.call_args
            self.assertIn('embed', kwargs)
            self.assertEqual(kwargs['embed'].title, "⚠️ خطأ")

if __name__ == "__main__":
    unittest.main()
