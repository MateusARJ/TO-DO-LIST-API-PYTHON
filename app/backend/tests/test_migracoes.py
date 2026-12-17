from alembic import command


def test_migracoes_correspondem_aos_models(alembic_config):
    command.upgrade(alembic_config, 'head')
    # Falha se algum model mudou sem uma migração nova.
    command.check(alembic_config)
    command.downgrade(alembic_config, 'base')
    command.upgrade(alembic_config, 'head')
