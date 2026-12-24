import asyncio
import logging

import pycord.multicog
from discord import ApplicationContext, Intents

from pzsd_bot.client import Client
from pzsd_bot.db import engine
from pzsd_bot.errors import on_application_command_error as handle_application_command_error
from pzsd_bot.settings import Bot

logger = logging.getLogger(__name__)

bot = pycord.multicog.Bot(intents=Intents.all())
bot.client = Client()


@bot.event
async def on_application_command_error(ctx: ApplicationContext, error: Exception) -> None:
    await handle_application_command_error(ctx, error)


@bot.event
async def on_ready():
    await bot.client.start()
    logger.info("Logged in as %s", bot.user)


async def run_bot():
    try:
        async with bot:
            bot.load_extensions("pzsd_bot.cogs", recursive=True)
            await bot.start(Bot.token)
    finally:
        await engine.dispose()
        await bot.client.close()


try:
    asyncio.run(run_bot())
except KeyboardInterrupt:
    logger.info("Exiting.")
