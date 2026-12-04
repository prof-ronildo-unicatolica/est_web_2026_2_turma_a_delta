
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import settings
from app.models.base import Base

# Importar todos os modelos para registrá-los no metadata.
from app.models.usuario import Usuario
from app.models.cidade import Cidade
from app.models.hotel import Hotel
from app.models.quarto import Quarto
from app.models.tarifa_temporada import TarifaTemporada
from app.models.comodidade import Comodidade
from app.models.hotel_comodidade import HotelComodidade
from app.models.reserva import Reserva
from app.models.avaliacao import Avaliacao
from app.models.servico_adicional import ServicoAdicional
from app.models.reserva_servico import ReservaServico


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Escapar '%' para evitar erros de interpolação do ConfigParser
# quando a senha do PostgreSQL contém caracteres especiais.
database_url = settings.SQLALCHEMY_DATABASE_URI.replace("%", "%%")

config.set_main_option("sqlalchemy.url", database_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()

    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
