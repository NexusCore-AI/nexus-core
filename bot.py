import os
import asyncio
import discord
from discord.ext import commands
from openai import AsyncOpenAI

# Конфигурация узла (ключи задаются через переменные окружения)
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "YOUR_DISCORD_TOKEN")
AI_API_KEY = os.getenv("AI_API_KEY", "YOUR_API_KEY")
TARGET_CHANNEL_ID = 1556316601698095225

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Универсальный клиент (подхватывает OpenRouter / OpenAI-совместимые ключи)
client = AsyncOpenAI(
    api_key=AI_API_KEY,
    base_url="https://openrouter.ai" if AI_API_KEY.startswith("sk-or-") else None
)

@bot.event
async def on_ready():
    print(f"[NEXUS CORE] Online as {bot.user} | Target Channel: {TARGET_CHANNEL_ID}")

@bot.event
async def on_message(message):
    if message.author.bot or message.channel.id != TARGET_CHANNEL_ID:
        return

    if message.content.startswith("!"):
        await bot.process_commands(message)
        return

    async with message.channel.typing():
        try:
            response = await client.chat.completions.create(
                model="google/gemini-2.0-flash-exp:free",
                messages=[
                    {"role": "system", "content": "Ты — системное ядро Nexus Core. Отвечай кратко, по делу и без воды."},
                    {"role": "user", "content": message.content}
                ]
            )
            reply = response.choices[0].message.content
            await message.reply(reply[:2000])
        except Exception as e:
            await message.reply(f"[SYSTEM ERROR] `{e}`")

@bot.command()
async def status(ctx):
    if ctx.channel.id == TARGET_CHANNEL_ID:
        await ctx.send(f"**NEXUS CORE // ONLINE** | Ping: `{round(bot.latency * 1000)}ms`")

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
