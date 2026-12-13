import asyncio
import json
import os
from aiohttp import web
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

DATA_FILE = "welcome_data.json"

BANNER_URL = "https://cdn.discordapp.com/attachments/1426091149738639400/1581754631640584272/image0.gif?ex=6b20434b&is=6b1ef1cb&hm=e1919f3fa8c66a934898e145e75d53ac61c4538328c1d315122ab5e5cad9c676&"


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def ordinal(n: int) -> str:
    if 11 <= (n % 100) <= 13:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def build_welcome_embed(member: discord.Member) -> discord.Embed:
    guild = member.guild

    description = (
        f"<a:heart:1581431633909776395> ***We’re glad to have you here. Be respectful, stay connected, & enjoy your experience!*** <a:heart:1581431633909776395>\n\n"
        f"~ *Must check* <a:fire:1575150843106435114>\n"
        f"<#1520907082847617065>\n"
        f"<#1536703893021401138>\n"
        f"<#1317491174474387518>"
    )

    embed = discord.Embed(
        description=description,
        color=0x2B2D31
    )

    embed.set_thumbnail(url=member.display_avatar.url)

    if BANNER_URL:
        embed.set_image(url=BANNER_URL)

    member_ord = ordinal(guild.member_count)
    footer_icon = guild.icon.url if guild.icon else member.display_avatar.url
    embed.set_footer(text=f"You are {member_ord} Member !", icon_url=footer_icon)
    return embed


async def send_welcome_payload(channel: discord.abc.Messageable, member: discord.Member):
    content = (
        f"<a:crown:1575149208602673152>"
        f"𝑾𝒍𝒄𝒎 {member.mention}  𝒕𝒐 𝑲𝑨𝑳𝒀𝑼𝑮 🕊️🩵! "
    )
    embed = build_welcome_embed(member)
    await channel.send(content=content, embed=embed)


async def health_handler(request):
    return web.Response(text="KALYUG Welcome Bot is alive!")


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", health_handler)
    app.router.add_get("/health", health_handler)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()


class WelcomeBot(commands.Bot):
    async def setup_hook(self):
        self.loop.create_task(start_web_server())


bot = WelcomeBot(command_prefix="!", intents=intents, help_command=None)


@bot.event
async def on_ready():
    print(f"KALYUG Welcome Bot Is Rdy: {bot.user}")


@bot.event
async def on_member_join(member: discord.Member):
    if member.bot:
        return

    data = load_data()
    guild_id = str(member.guild.id)
    if guild_id in data:
        channel = member.guild.get_channel(data[guild_id])
        if channel:
            await send_welcome_payload(channel, member)


@bot.command()
@commands.has_permissions(administrator=True)
async def setwelcome(ctx, channel: discord.TextChannel = None):
    channel = channel or ctx.channel
    data = load_data()
    data[str(ctx.guild.id)] = channel.id
    save_data(data)
    await ctx.send(f"Welcome channel has been set up : {channel.mention}")


@bot.command()
@commands.has_permissions(administrator=True)
async def testwlcm(ctx):
    await send_welcome_payload(ctx.channel, ctx.author)


TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN environment variable set nahi hai!")

bot.run(TOKEN)
