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
                        embed = discord.Embed(
                            title="🚀 عملة جديدة ظهرت على DRC-20!",
                            description=f"تم اكتشاف عملة جديدة: **{latest_token}**",
                            color=0x2ECC71,  # Green
                            url=f"https://doggy.market/token/{latest_token}"
                        )
                        embed.add_field(name="📛 الرمز", value=f"`{latest_token}`", inline=True)
                        embed.add_field(name="🌐 الرابط", value=f"[اضغط هنا للعرض](https://doggy.market/token/{latest_token})", inline=True)
                        embed.set_footer(text="Doggy Market Monitor")
                        await channel.send(embed=embed)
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
    await ctx.send("🏓 البوت شغّال تمام!")


@bot.command()
async def start(ctx):
    await ctx.send("🚀 تم تشغيل نظام المراقبة للعملات!")


@bot.command()
async def info(ctx):
    embed = discord.Embed(
        title="🤖 معلومات البوت",
        description="أنا بوت مراقبة العملات الجديدة على موقع doggy.market!\nتابعني وراح أخبرك بأحدث العملات أول بأول 🔥",
        color=0x3498DB  # Blue
    )
    embed.set_footer(text="تم التطوير بواسطة Jules")
    await ctx.send(embed=embed)


@bot.command()
async def helpme(ctx):
    embed = discord.Embed(
        title="🧾 أوامر البوت المتوفرة",
        description="إليك قائمة بالأوامر التي يمكنك استخدامها:",
        color=0xE67E22  # Orange
    )
    embed.add_field(name="`!ping`", value="تأكد إن البوت شغّال", inline=False)
    embed.add_field(name="`!start`", value="تشغيل نظام المراقبة", inline=False)
    embed.add_field(name="`!info`", value="معلومات عن البوت", inline=False)
    embed.add_field(name="`!helpme`", value="عرض هذه الرسالة", inline=False)
    embed.add_field(name="`!check`", value="فحص العملات الجديدة الآن", inline=False)
    embed.add_field(name="`testnewtoken`", value="اختبار رسالة عملة جديدة", inline=False)

    await ctx.send(embed=embed)


@bot.command()
async def testnewtoken(ctx):
    embed = discord.Embed(
        title="🚀 عملة جديدة ظهرت على DRC-20!",
        description="هذا اختبار لرسالة العملة الجديدة.",
        color=0x2ECC71,  # Green
        url="https://doggy.market/token/TEST123"
    )
    embed.add_field(name="📛 الرمز", value="`TEST123`", inline=True)
    embed.add_field(name="🌐 الرابط", value="[اضغط هنا للعرض](https://doggy.market/token/TEST123)", inline=True)
    embed.set_footer(text="Doggy Market Monitor (Test Mode)")
    await ctx.send(embed=embed)


@bot.command()
async def check(ctx):
    await ctx.send("🔍 جاري فحص العملات الجديدة على doggy.market ...")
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
                color=0x2ECC71,  # Green
                url=f"https://doggy.market/token/{token_name}"
            )
            embed.add_field(name="🔸 الإسم", value=f"`{token_name}`", inline=True)
            embed.add_field(name="🔢 Mint", value=f"`{mint_info}`", inline=True)
            embed.add_field(name="📦 الكمية", value=f"`{total_supply}`", inline=True)
            embed.set_footer(text="Doggy Market Monitor")

            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(
                title="❌ لم يتم العثور على أي عملة",
                description="لا توجد عملات جديدة حالياً.",
                color=0xE74C3C  # Red
            )
            await ctx.send(embed=embed)
    except Exception as e:
        embed = discord.Embed(
            title="⚠️ حدث خطأ",
            description="حدث خطأ أثناء جلب البيانات.",
            color=0xE74C3C  # Red
        )
        await ctx.send(embed=embed)
        print(f"[Error] {e}")


if __name__ == "__main__":
    keep_alive()
    bot.run(TOKEN)
