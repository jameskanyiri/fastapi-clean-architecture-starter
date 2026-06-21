from app.core.data.source.local.database import Database
from app.core.providers.env_config import get_env_config


def create_tables() -> None:
    """Create local development tables.

    This keeps the starter runnable without Alembic. For production apps, set
    AUTO_CREATE_TABLES=false and add migrations when your schema stabilizes.
    """
    database = Database(get_env_config())
    database.Base.metadata.create_all(bind=database.engine)
