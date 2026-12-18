from alembic import context

from app.db import Base, engine
from app import models  # noqa: F401  регистрирует таблицы в Base.metadata

target_metadata = Base.metadata


def run_offline():
    context.configure(url=engine.url.render_as_string(hide_password=False),
                      target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_online():
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_offline()
else:
    run_online()
