import pytest
from sqlalchemy.exc import InterfaceError

from pzsd_bot.db import with_interface_error_retry


def make_interface_error() -> InterfaceError:
    return InterfaceError("SELECT 1", {}, RuntimeError("connection is closed"))


@pytest.mark.asyncio
async def test_with_interface_error_retry_retries_once() -> None:
    calls = 0

    async def operation() -> str:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise make_interface_error()
        return "ok"

    assert await with_interface_error_retry(operation) == "ok"
    assert calls == 2


@pytest.mark.asyncio
async def test_with_interface_error_retry_reraises_after_last_attempt() -> None:
    calls = 0

    async def operation() -> None:
        nonlocal calls
        calls += 1
        raise make_interface_error()

    with pytest.raises(InterfaceError):
        await with_interface_error_retry(operation)
    assert calls == 2


@pytest.mark.asyncio
async def test_with_interface_error_retry_does_not_retry_other_errors() -> None:
    calls = 0

    async def operation() -> None:
        nonlocal calls
        calls += 1
        raise ValueError("boom")

    with pytest.raises(ValueError):
        await with_interface_error_retry(operation)
    assert calls == 1
