"""Configuração lida do ambiente ou do arquivo .env."""

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class CorsSettings(BaseSettings):
    """Separada para ser lida na importação sem exigir os segredos."""

    model_config = SettingsConfigDict(
        env_file=('.env', '../../.env'),
        env_file_encoding='utf-8',
        extra='ignore',
    )

    # Origens do frontend, separadas por vírgula.
    CORS_ORIGINS: str = 'http://localhost:5173,http://127.0.0.1:5173'

    @property
    def origens(self) -> list[str]:
        return [
            origem.strip().rstrip('/')
            for origem in self.CORS_ORIGINS.split(',')
            if origem.strip()
        ]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=('.env', '../../.env'),
        env_file_encoding='utf-8',
        extra='ignore',
    )

    DATABASE_URL: str
    # Sem valor padrão: cada ambiente gera a sua chave.
    SECRET_KEY: str = Field(min_length=32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(30, gt=0)

    @field_validator('DATABASE_URL')
    @classmethod
    def usar_psycopg(cls, url: str) -> str:
        # Plataformas de deploy entregam `postgres://` sem o driver.
        for prefixo in ('postgres://', 'postgresql://'):
            if url.startswith(prefixo):
                return 'postgresql+psycopg://' + url.removeprefix(prefixo)
        return url
