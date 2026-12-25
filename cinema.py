import os
import random
import asyncio
import discord
from discord.ext import commands
import yt_dlp

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "YOUR_BOT_TOKEN")
VOICE_CHANNEL_ID = 123456789012345678  # Впиши ID голосового канала «Кинотеатр»
TEXT_CHANNEL_ID = 123456789012345678   # Впиши ID текстового чата для карточек эфира
CHANNEL_URL = "https://youtube.com"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

def fetch_all_videos():
    ydl_opts = {
        "extract_flat": True,
        "quiet": True,
        "skip_download": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(CHANNEL_URL, download=False)
        return [
            {
                "id": entry["id"],
                "title": entry.get("title", "Видео Компота"),
                "duration": entry.get("duration") or 900,
                "url": f"https://youtube.com{entry['id']}",
                "thumb": f"https://ytimg.com{entry['id']}/maxresdefault.jpg"
            }
            for entry in info.get("entries", []) if entry.get("id")
        ]

async def cinema_loop():
    await bot.wait_until_ready()
    voice_ch = bot.get_channel(VOICE_CHANNEL_ID)
    text_ch = bot.get_channel(TEXT_CHANNEL_ID)

    if voice_ch and not bot.voice_clients:
        await voice_ch.connect()

    videos = []
    while not bot.is_closed():
        if not videos:
            loop = asyncio.get_running_loop()
            videos = await loop.run_in_executor(None, fetch_all_videos)
            random.shuffle(videos)

        video = videos.pop()
        mins, secs = divmod(int(video["duration"]), 60)

        await bot.change_presence(
            activity=discord.Streaming(name=video["title"][:120], url=video["url"])
        )

        if text_ch:
            embed = discord.Embed(
                title=f"🎬 СЕЙЧАС В ЭФИРЕ: {video['title']}",
                url=video["url"],
                description=f"Длительность: **{mins:02d}:{secs:02d}**\nСледующий случайный ролик запустится автоматически после окончания.",
                color=0x000000
            )
            embed.set_image(url=video["thumb"])
            await text_ch.send(embed=embed)

        await asyncio.sleep(int(video["duration"]) + 3)

@bot.event
async def on_ready():
    print(f"[NEXUS CINEMA] Online as {bot.user}")
    bot.loop.create_task(cinema_loop())

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
