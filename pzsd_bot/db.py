import logging
from collections.abc import Awaitable, Callable
from typing import TypeVar

from sqlalchemy.exc import InterfaceError
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from pzsd_bot.settings import DB_CONNECTION_STR

logger = logging.getLogger(__name__)

engine = create_async_engine(DB_CONNECTION_STR)
Session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

T = TypeVar("T")


async def with_interface_error_retry(operation: Callable[[], Awaitable[T]], attempts: int = 2) -> T:
    """Run a database operation again on a new connection when the pool handed us a broken one."""
    for attempt in range(1, attempts + 1):
        try:
            return await operation()
        except InterfaceError:
            if attempt >= attempts:
                raise
            logger.warning("Database InterfaceError on attempt %s/%s, retrying", attempt, attempts)
    raise AssertionError("unreachable")
