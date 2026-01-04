"""Storing all the configuration settings for the MCP."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    database_url: str = Field(
        ...,
        description="PostgreSQL database connection URL",
    )

    query_timeout: int = Field(
        default=30,
        description="Query timeout in seconds",
        ge=1,
    )

    max_rows: int = Field(
        default=1000,
        description="Maximum number of rows to return",
        ge=1,
    )

    read_only: bool = Field(
        default=True,
        description="Whether to enforce read-only mode",
    )

    def __repr__(self) -> str:
        return (
            f"Config(database_url='***', query_timeout={self.query_timeout}, "
            f"max_rows={self.max_rows}, read_only={self.read_only})"
        )


# Global settings instance
_config: Settings | None = None


def get_settings() -> Settings:
    """Get or create the global configuration instance."""
    global _config
    if _config is None:
        _config = Settings()
    return _config
