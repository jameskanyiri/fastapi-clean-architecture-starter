from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config.env_config import EnvConfig
from app.core.data.source.local.base import Base


class Database:
    """Owns the SQLAlchemy engine and session factory."""

    def __init__(self, config: EnvConfig):
        connect_args = (
            {"check_same_thread": False}
            if config.database_url.startswith("sqlite")
            else {}
        )
        self.engine = create_engine(
            config.database_url,
            echo=config.database_echo,
            connect_args=connect_args,
        )
        self.session = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
        )
        self.Base = Base

    def get_session(self) -> Generator[Session, None, None]:
        session = self.session()
        try:
            yield session
        finally:
            session.close()
