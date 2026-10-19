from __future__ import annotations

from collections.abc import Iterator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.config import get_settings

_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None


def create_sync_engine(url: str | None = None) -> Engine:
    database_url = url or get_settings().database_url.get_secret_value()
    connect_args: dict[str, object] = {}
    if database_url.startswith("postgresql"):
        connect_args = {"connect_timeout": 10}
    return create_engine(database_url, pool_pre_ping=True, connect_args=connect_args)


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        _engine = create_sync_engine()
    return _engine


def get_session_factory(engine: Engine | None = None) -> sessionmaker[Session]:
    global _session_factory
    if engine is not None:
        return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    if _session_factory is None:
        _session_factory = sessionmaker(
            bind=get_engine(),
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
        )
    return _session_factory


def get_db_session() -> Iterator[Session]:
    factory = get_session_factory()
    with factory() as session:
        yield session


def dispose_engine() -> None:
    global _engine, _session_factory
    if _engine is not None:
        _engine.dispose()
        _engine = None
    _session_factory = None


def ping_ready(engine: Engine | None = None, timeout_seconds: float = 5.0) -> bool:
    target = engine or get_engine()
    try:
        with target.connect() as connection:
            connection.execution_options(timeout=timeout_seconds)
            connection.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError:
        return False
    except Exception:  # noqa: BLE001 - readiness probe must never raise
        return False

