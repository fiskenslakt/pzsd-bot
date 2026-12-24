from unittest.mock import AsyncMock, MagicMock

import pytest
from discord.errors import ApplicationCommandInvokeError
from sqlalchemy.exc import InterfaceError

from pzsd_bot.errors import DATABASE_UNAVAILABLE_MESSAGE, on_application_command_error


def make_interface_error() -> InterfaceError:
    return InterfaceError("SELECT 1", {}, RuntimeError("connection is closed"))


def make_context(responded: bool = False) -> MagicMock:
    ctx = MagicMock()
    ctx.command = "leaderboard"
    ctx.response.is_done.return_value = responded
    ctx.respond = AsyncMock()
    ctx.followup.send = AsyncMock()
    return ctx


@pytest.mark.asyncio
async def test_interface_error_responds_with_database_message() -> None:
    ctx = make_context()

    await on_application_command_error(ctx, ApplicationCommandInvokeError(make_interface_error()))

    ctx.respond.assert_awaited_once_with(DATABASE_UNAVAILABLE_MESSAGE, ephemeral=True)
    ctx.followup.send.assert_not_awaited()


@pytest.mark.asyncio
async def test_interface_error_uses_followup_when_interaction_was_answered() -> None:
    ctx = make_context(responded=True)

    await on_application_command_error(ctx, make_interface_error())

    ctx.followup.send.assert_awaited_once_with(DATABASE_UNAVAILABLE_MESSAGE, ephemeral=True)
    ctx.respond.assert_not_awaited()


@pytest.mark.asyncio
async def test_other_errors_are_not_answered() -> None:
    ctx = make_context()

    await on_application_command_error(ctx, ApplicationCommandInvokeError(ValueError("boom")))

    ctx.respond.assert_not_awaited()
    ctx.followup.send.assert_not_awaited()
