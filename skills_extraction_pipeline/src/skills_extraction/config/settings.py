"""
Application Settings
====================

Pydantic settings for type-safe configuration with environment variable support.

Usage:
    >>> from skills_extraction.config import get_settings
    >>> settings = get_settings()
    >>> print(settings.log_level)
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support.

    Settings can be configured via:
    1. Environment variables (highest priority)
    2. .env file
    3. Default values (lowest priority)

    Environment variables are prefixed with nothing by default.
    Example: LOG_LEVEL=DEBUG

    Attributes:
        app_env: Application environment (development/production/testing)
        debug: Enable debug mode
        log_level: Logging level
        log_format: Log output format (console/json)
        input_file: Default input file path
        output_dir: Default output directory
        text_column: Default text column name
        id_column: Default ID column name
        batch_size: Processing batch size
        skip_empty: Skip empty records
        extract_technical: Extract technical skills
        extract_soft_skills: Extract soft skills
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_env: Literal["development", "production", "testing"] = Field(
        default="development",
        description="Application environment",
    )
    debug: bool = Field(
        default=False,
        description="Enable debug mode",
    )

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Logging level",
    )
    log_format: Literal["console", "json"] = Field(
        default="console",
        description="Log output format",
    )
    log_file: Path | None = Field(
        default=None,
        description="Log file path",
    )

    # Input/Output
    input_file: Path = Field(
        default=Path("data/01_raw/job_descriptions.csv"),
        description="Default input file path",
    )
    output_dir: Path = Field(
        default=Path("data/03_processed"),
        description="Default output directory",
    )
    skills_dictionary: Path = Field(
        default=Path("configs/skills_dictionary.yaml"),
        description="Skills dictionary path",
    )

    # Processing
    text_column: str = Field(
        default="jd",
        description="Column containing job descriptions",
    )
    id_column: str | None = Field(
        default=None,
        description="Column containing unique IDs",
    )
    batch_size: int = Field(
        default=1000,
        ge=1,
        le=100000,
        description="Processing batch size",
    )
    skip_empty: bool = Field(
        default=True,
        description="Skip empty records",
    )

    # Extraction
    extract_technical: bool = Field(
        default=True,
        description="Extract technical skills",
    )
    extract_soft_skills: bool = Field(
        default=True,
        description="Extract soft skills",
    )
    min_skill_length: int = Field(
        default=2,
        ge=1,
        le=50,
        description="Minimum skill length",
    )
    case_sensitive: bool = Field(
        default=False,
        description="Case-sensitive matching",
    )

    @field_validator("log_level", mode="before")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Ensure log level is uppercase."""
        return v.upper() if isinstance(v, str) else v

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.app_env == "production"

    @property
    def is_testing(self) -> bool:
        """Check if running in testing environment."""
        return self.app_env == "testing"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance.

    Returns:
        Settings instance (cached for performance).

    Example:
        >>> settings = get_settings()
        >>> print(settings.log_level)
        'INFO'
    """
    return Settings()


def clear_settings_cache() -> None:
    """Clear the settings cache.

    Useful for testing when you need to reload settings.
    """
    get_settings.cache_clear()
