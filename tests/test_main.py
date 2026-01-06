import unittest
from unittest.mock import AsyncMock, patch, MagicMock, ANY
import discord
from discord.ext import commands

# Import the bot commands from main.py
from main import ping, info, helpme, testnewtoken

class TestBotCommands(unittest.IsolatedAsyncioTestCase):
    async def test_ping(self):
        ctx = AsyncMock()
        await ping(ctx)
        # Check that embed was sent
        ctx.send.assert_called_once()
        call_args = ctx.send.call_args
        self.assertIn('embed', call_args.kwargs)
        embed = call_args.kwargs['embed']
        self.assertIsInstance(embed, discord.Embed)
        self.assertEqual(embed.title, "🏓 Pong!")
        self.assertEqual(embed.color.value, discord.Color.green().value)

    async def test_info(self):
        ctx = AsyncMock()
        await info(ctx)
        ctx.send.assert_called_once()
        call_args = ctx.send.call_args
        self.assertIn('embed', call_args.kwargs)
        embed = call_args.kwargs['embed']
        self.assertEqual(embed.title, "🤖 معلومات عن البوت")
        self.assertEqual(embed.color.value, discord.Color.blue().value)

    async def test_helpme(self):
        ctx = AsyncMock()
        await helpme(ctx)
        ctx.send.assert_called_once()
        call_args = ctx.send.call_args
        self.assertIn('embed', call_args.kwargs)
        embed = call_args.kwargs['embed']
        self.assertEqual(embed.title, "🧾 قائمة الأوامر")
        self.assertEqual(embed.color.value, discord.Color.orange().value)
        # Verify some fields exist
        field_names = [field.name for field in embed.fields]
        self.assertIn("!ping", field_names)
        self.assertIn("!start", field_names)

    async def test_testnewtoken(self):
        ctx = AsyncMock()
        await testnewtoken(ctx)
        ctx.send.assert_called_once()
        call_args = ctx.send.call_args
        self.assertIn('embed', call_args.kwargs)
        embed = call_args.kwargs['embed']
        self.assertEqual(embed.title, "🚀 عملة جديدة ظهرت على DRC-20!")
        self.assertEqual(embed.color.value, discord.Color.green().value)

if __name__ == '__main__':
    unittest.main()
