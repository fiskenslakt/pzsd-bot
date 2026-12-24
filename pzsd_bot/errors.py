import logging

from discord import ApplicationContext
from discord.errors import ApplicationCommandInvokeError
from sqlalchemy.exc import InterfaceError

logger = logging.getLogger(__name__)

DATABASE_UNAVAILABLE_MESSAGE = "Something went wrong while talking to the database. Please try again in a moment."


def _original_error(error: BaseException) -> BaseException:
    if isinstance(error, ApplicationCommandInvokeError):
        return error.original
    return error


async def on_application_command_error(ctx: ApplicationContext, error: Exception) -> None:
    if isinstance(_original_error(error), InterfaceError):
        logger.warning(
            "Database interface error during command %s",
            getattr(ctx, "command", None),
            exc_info=(type(error), error, error.__traceback__),
        )
        if ctx.response.is_done():
            await ctx.followup.send(DATABASE_UNAVAILABLE_MESSAGE, ephemeral=True)
        else:
            await ctx.respond(DATABASE_UNAVAILABLE_MESSAGE, ephemeral=True)
        return

    logger.error(
        "Unhandled error during application command %s",
        getattr(ctx, "command", None),
        exc_info=(type(error), error, error.__traceback__),
    )
