"""
database configuration file. opted to go with SQLAlchemy ORM now instead of raw
sql since I only have a limited number of tables in the application.

we run on sqlite for local development and the test suite, but every setting
here is written so that simply swapping DATABASE_URL to the another relational
SQL-based db is all that is needed to move to production. backend specific
arguments are therefore applied conditionally rather than unconditionally.
"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from src.config import get_settings

settings = get_settings()
SQLALCHEMY_DATABASE_URL = settings.database_url

# engine kwargs that only make sense on either db backends
_engine_kwargs: dict = {"echo": False, "future": True}

# engine kwargs that only make sense in one db backend
if settings.is_sqlite:
    # sqlite is single-threaded, hence opting out of same thread guard allows
    # use of FastAPI's threadpool boosting performance
    _engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    # network databases: recycle connections so long lived deployments do not
    # trip over a server side timeout, and validate them before handing out.
    _engine_kwargs.update(
        pool_pre_ping=True,
        pool_recycle=1800,
    )

# define engine to use
engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    **_engine_kwargs,
)

# define database session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """
    Inherits DeclarativeBase for building every table using SQLAlachemy ORM

    it lives here (rather than in models.py) so that "Base.metadata" is
    available to both the models and the application lifespan without a circular
    import.
    """

    pass


async def get_db():
    """
    provides a session to our routes via dependency injection. the "with"
    provides context management, ensuring the session is always returned to the
    pool even if a route raises an error.
    """
    async with AsyncSessionLocal() as session:
        yield session


async def init_db() -> None:
    """Create the schema. Safe to call on every startup: it is additive only."""

    # Import here so every model is registered on Base.metadata first.
    from src.database import models  # noqa: F401

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
