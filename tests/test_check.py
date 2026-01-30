import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import sys
import os
import discord

# Ensure we can import main
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import main

class TestCheckCommand(unittest.IsolatedAsyncioTestCase):
    async def test_check_success(self):
        # Mock Context
        ctx = AsyncMock()
        # The first ctx.send returns a message object, which we verify edit() is called on
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        # Mock requests.get
        with patch('main.requests.get') as mock_get:
            # Mock HTML response
            mock_response = MagicMock()
            mock_response.text = """
            <html>
                <table>
                    <tbody>
                        <tr>
                            <td>MyToken</td>
                            <td>100%</td>
                            <td>21000000</td>
                        </tr>
                    </tbody>
                </table>
            </html>
            """
            mock_get.return_value = mock_response

            # Run the command
            # Access the underlying function from the Command object
            await main.check.callback(ctx)

            # Verify interactions
            # 1. Initial Loading Message
            self.assertTrue(ctx.send.called)
            call_args = ctx.send.call_args
            kwargs = call_args.kwargs

            # We expect an embed for the loading state
            self.assertIn('embed', kwargs, "Expected 'embed' in ctx.send arguments")
            loading_embed = kwargs['embed']
            self.assertIsInstance(loading_embed, discord.Embed)
            self.assertIn("جاري الفحص", loading_embed.title)
            self.assertEqual(loading_embed.color.value, discord.Color.blue().value)

            # 2. Edit with Success Message
            self.assertTrue(msg_mock.edit.called)
            edit_args = msg_mock.edit.call_args
            edit_kwargs = edit_args.kwargs

            self.assertIn('embed', edit_kwargs, "Expected 'embed' in msg.edit arguments")
            success_embed = edit_kwargs['embed']
            self.assertIsInstance(success_embed, discord.Embed)
            self.assertEqual(success_embed.color.value, discord.Color.green().value)

            # Check fields
            field_names = [f.name for f in success_embed.fields]
            field_values = [f.value for f in success_embed.fields]
            self.assertTrue(any("MyToken" in v for v in field_values), "Token name not found in embed fields")

    async def test_check_empty(self):
        ctx = AsyncMock()
        msg_mock = AsyncMock()
        ctx.send.return_value = msg_mock

        with patch('main.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.text = "<html></html>" # No table
            mock_get.return_value = mock_response

            await main.check.callback(ctx)

            # Verify Error/Empty Embed
            self.assertTrue(msg_mock.edit.called)
            edit_kwargs = msg_mock.edit.call_args.kwargs
            error_embed = edit_kwargs['embed']
            self.assertEqual(error_embed.color.value, discord.Color.red().value)
            self.assertIn("لم يتم العثور", error_embed.description)
