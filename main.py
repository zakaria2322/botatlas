import os
import discord
import asyncio
import requests
from bs4 import BeautifulSoup
from discord.ext import commands
from keep_alive import keep_alive

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_NAME = os.getenv("CHANNEL_NAME")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

last_seen_token = None


async def fetch_new_token():
    global last_seen_token
    await bot.wait_until_ready()

    while not bot.is_closed():
        try:
            response = requests.get("https://doggy.market/drc-20")
            soup = BeautifulSoup(response.text, "html.parser")

            tokens = soup.select("a[href^='/token/']")
            if tokens:
                latest_token = tokens[0].get("href").split("/")[-1]

                if latest_token != last_seen_token:
                    last_seen_token = latest_token

                    channel = discord.utils.get(bot.get_all_channels(),
                                                name=CHANNEL_NAME)
                    if channel:
                        await channel.send(
                            f"🚀 عملة جديدة ظهرت على DRC-20!\n"
                            f"📛 الرمز: {latest_token}\n"
                            f"🌐 https://doggy.market/token/{latest_token}")
        except Exception as e:
            print(f"❌ حدث خطأ أثناء قراءة الموقع: {e}")

        await asyncio.sleep(60)  # كل دقيقة


@bot.event
async def on_ready():
    print(f"✅ تم تسجيل الدخول كبوت: {bot.user}")
    channel = discord.utils.get(bot.get_all_channels(), name=CHANNEL_NAME)
    if channel:
        await channel.send("✅ البوت متصل الآن ويعمل بشكل جيد!")
    else:
        print("❌ لم أتمكن من العثور على القناة.")
    bot.loop.create_task(fetch_new_token())


@bot.command()
async def ping(ctx):
    embed = discord.Embed(
        title="🏓 Pong!",
        description="البوت شغّال تمام ويعمل بكفاءة!",
        color=discord.Color.green()
    )
    await ctx.send(embed=embed)


@bot.command()
async def start(ctx):
    embed = discord.Embed(
        title="🚀 تم التشغيل",
        description="تم تشغيل نظام المراقبة للعملات بنجاح!",
        color=discord.Color.green()
    )
    await ctx.send(embed=embed)


@bot.command()
async def info(ctx):
    embed = discord.Embed(
        title="🤖 معلومات عن البوت",
        description="أنا بوت مراقبة العملات الجديدة على موقع **doggy.market**! 🐶\n\nتابعني وراح أخبرك بأحدث العملات أول بأول 🔥",
        color=discord.Color.blue()
    )
    embed.add_field(name="المطور", value="Palette", inline=True)
    embed.set_footer(text="نعمل من أجل مستقبل أفضل 🚀")
    await ctx.send(embed=embed)


@bot.command()
async def helpme(ctx):
    embed = discord.Embed(
        title="🧾 قائمة الأوامر",
        description="إليك قائمة بالأوامر التي يمكنك استخدامها:",
        color=discord.Color.orange()
    )

    commands_list = [
        ("!ping", "تأكد إن البوت شغّال"),
        ("!start", "تشغيل نظام المراقبة"),
        ("!info", "معلومات عن البوت"),
        ("!helpme", "عرض هذه الرسالة"),
        ("!check", "فحص العملات الجديدة الآن"),
        ("!testnewtoken", "اختبار رسالة عملة جديدة")
    ]

    for command, desc in commands_list:
        embed.add_field(name=command, value=desc, inline=False)

    await ctx.send(embed=embed)


@bot.command()
async def testnewtoken(ctx):
    embed = discord.Embed(
        title="🚀 عملة جديدة ظهرت على DRC-20!",
        description="تم رصد عملة جديدة للتو!",
        color=discord.Color.green()
    )
    embed.add_field(name="📛 الرمز", value="TEST123", inline=True)
    embed.add_field(name="🌐 الرابط", value="[اضغط هنا](https://doggy.market/token/TEST123)", inline=True)
    embed.set_thumbnail(url="https://doggy.market/static/img/logo.png") # Hypothetical logo URL
    await ctx.send(embed=embed)


@bot.command()
async def check(ctx):
    loading_embed = discord.Embed(
        description="🔍 جاري فحص العملات الجديدة على doggy.market ...",
        color=discord.Color.blue()
    )
    message = await ctx.send(embed=loading_embed)

    try:
        url = "https://doggy.market/drc-20"
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")

        first_token = soup.select_one("table tbody tr")
        if first_token:
            cols = first_token.find_all("td")
            token_name = cols[0].text.strip()
            mint_info = cols[1].text.strip()
            total_supply = cols[2].text.strip()

            embed = discord.Embed(
                title="🆕 تم العثور على عملة جديدة",
                color=discord.Color.green(),
                url=f"https://doggy.market/token/{token_name}"
            )
            embed.add_field(name="🔸 الإسم", value=f"`{token_name}`", inline=True)
            embed.add_field(name="🔢 Mint", value=f"`{mint_info}`", inline=True)
            embed.add_field(name="📦 الكمية", value=f"`{total_supply}`", inline=False)
            embed.set_footer(text="Doggy Market Monitor")

            await message.edit(embed=embed)
        else:
            error_embed = discord.Embed(
                description="❌ لم يتم العثور على أي عملة حالياً.",
                color=discord.Color.red()
            )
            await message.edit(embed=error_embed)

    except Exception as e:
        error_embed = discord.Embed(
            title="⚠️ خطأ",
            description="حدث خطأ أثناء جلب البيانات.",
            color=discord.Color.red()
        )
        await message.edit(embed=error_embed)
        print(f"[Error] {e}")


if __name__ == "__main__":
    keep_alive()
    bot.run(TOKEN)
