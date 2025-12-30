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

def create_alert_embed(token_name):
    """Creates a Discord Embed for new token alerts."""
    embed = discord.Embed(
        title="🚀 عملة جديدة ظهرت على DRC-20!",
        description=f"ظهرت عملة جديدة الآن على شبكة Dogecoin.",
        color=discord.Color.green()
    )
    embed.add_field(name="📛 الرمز", value=f"`{token_name}`", inline=True)
    embed.add_field(name="🌐 الرابط", value=f"[اضغط هنا لعرض العملة](https://doggy.market/token/{token_name})", inline=False)
    embed.set_thumbnail(url="https://doggy.market/img/doggy-logo.png") # Optional: Adding a relevant image if available or generic
    embed.set_footer(text="Bot Monitor • DRC-20")
    return embed

def create_check_embed(token_name, mint_info, total_supply):
    """Creates a Discord Embed for token check results."""
    embed = discord.Embed(
        title="🔍 نتيجة الفحص",
        color=discord.Color.blue()
    )
    embed.add_field(name="📛 الإسم", value=f"`{token_name}`", inline=True)
    embed.add_field(name="🔢 Mint", value=f"`{mint_info}`", inline=True)
    embed.add_field(name="📦 الكمية", value=f"`{total_supply}`", inline=True)
    embed.set_footer(text="Data from doggy.market")
    return embed


async def fetch_new_token():
    global last_seen_token
    await bot.wait_until_ready()

    while not bot.is_closed():
        try:
            # Added User-Agent for better reliability
            headers = {"User-Agent": "Mozilla/5.0"}
            response = requests.get("https://doggy.market/drc-20", headers=headers)
            soup = BeautifulSoup(response.text, "html.parser")

            tokens = soup.select("a[href^='/token/']")
            if tokens:
                latest_token = tokens[0].get("href").split("/")[-1]

                if latest_token != last_seen_token:
                    last_seen_token = latest_token

                    channel = discord.utils.get(bot.get_all_channels(),
                                                name=CHANNEL_NAME)
                    if channel:
                        await channel.send(embed=create_alert_embed(latest_token))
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
        description="أنا بوت مراقبة العملات الجديدة على موقع **doggy.market**!\nتابعني وراح أخبرك بأحدث العملات أول بأول 🔥",
        color=discord.Color.gold()
    )
    await ctx.send(embed=embed)


@bot.command()
async def helpme(ctx):
    embed = discord.Embed(
        title="🧾 أوامر البوت المتوفرة",
        color=discord.Color.purple()
    )
    embed.add_field(name="!ping", value="تأكد إن البوت شغّال", inline=False)
    embed.add_field(name="!start", value="تشغيل نظام المراقبة", inline=False)
    embed.add_field(name="!info", value="معلومات عن البوت", inline=False)
    embed.add_field(name="!helpme", value="عرض هذه الرسالة", inline=False)
    embed.add_field(name="!check", value="فحص العملات الجديدة الآن", inline=False)
    embed.add_field(name="!testnewtoken", value="اختبار رسالة عملة جديدة", inline=False)

    await ctx.send(embed=embed)


@bot.command()
async def testnewtoken(ctx):
    await ctx.send(embed=create_alert_embed("TEST1234"))


@bot.command()
async def check(ctx):
    msg = await ctx.send("🔍 جاري فحص العملات الجديدة على doggy.market ...")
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

            await msg.edit(content="", embed=create_check_embed(token_name, mint_info, total_supply))
        else:
            await msg.edit(content="❌ لم يتم العثور على أي عملة حالياً.")
    except Exception as e:
        await msg.edit(content="⚠️ حدث خطأ أثناء جلب البيانات.")
        print(f"[Error] {e}")


if __name__ == "__main__":
    keep_alive()
    bot.run(TOKEN)
