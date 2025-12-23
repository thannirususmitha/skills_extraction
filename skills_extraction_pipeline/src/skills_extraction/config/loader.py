"""
Configuration Loader
====================

Handles loading and validating YAML configuration files.

Usage:
    >>> from skills_extraction.config import load_config
    >>> config = load_config("configs/config.yaml")
    >>> print(config.input.file_path)
"""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, field_validator, model_validator

from skills_extraction.utils.exceptions import ConfigurationError


class InputConfig(BaseModel):
    """Input configuration settings."""

    file_path: Path = Field(..., description="Path to input file")
    text_column: str = Field(..., description="Column with job descriptions")
    id_column: str | None = Field(None, description="Column with unique IDs")
    encoding: str = Field("utf-8", description="File encoding")

    @field_validator("file_path", mode="before")
    @classmethod
    def validate_file_path(cls, v: Any) -> Path:
        """Convert string to Path."""
        return Path(v) if isinstance(v, str) else v


class OutputConfig(BaseModel):
    """Output configuration settings."""

    file_path: Path = Field(..., description="Path for output file")
    format: str = Field("csv", pattern="^(csv|json)$", description="Output format")
    include_skill_count: bool = Field(True, description="Include skill count column")
    skills_format: str = Field(
        "comma",
        pattern="^(comma|json)$",
        description="Skills list format",
    )

    @field_validator("file_path", mode="before")
    @classmethod
    def validate_file_path(cls, v: Any) -> Path:
        """Convert string to Path."""
        return Path(v) if isinstance(v, str) else v


class ExtractionConfig(BaseModel):
    """Extraction configuration settings."""

    extract_technical: bool = Field(True, description="Extract technical skills")
    extract_soft_skills: bool = Field(True, description="Extract soft skills")
    skills_dictionary: Path = Field(
        Path("configs/skills_dictionary.yaml"),
        description="Skills dictionary path",
    )
    custom_skills_file: Path | None = Field(None, description="Custom skills file")
    min_skill_length: int = Field(2, ge=1, le=50, description="Minimum skill length")
    case_sensitive: bool = Field(False, description="Case-sensitive matching")

    @field_validator("skills_dictionary", "custom_skills_file", mode="before")
    @classmethod
    def validate_paths(cls, v: Any) -> Path | None:
        """Convert string to Path."""
        if v is None:
            return None
        return Path(v) if isinstance(v, str) else v


class ProcessingConfig(BaseModel):
    """Processing configuration settings."""

    limit: int | None = Field(None, ge=1, description="Record limit")
    batch_size: int = Field(1000, ge=1, le=100000, description="Batch size")
    skip_empty: bool = Field(True, description="Skip empty records")
    show_progress: bool = Field(True, description="Show progress bar")
    n_workers: int | None = Field(None, ge=1, description="Parallel workers")


class LoggingConfig(BaseModel):
    """Logging configuration settings."""

    level: str = Field("INFO", description="Log level")
    format: str = Field("console", pattern="^(console|json)$", description="Log format")
    file: Path | None = Field(None, description="Log file path")
    log_failures: bool = Field(True, description="Log failed records")
    failures_file: Path = Field(
        Path("logs/failed_records.csv"),
        description="Failed records file",
    )

    @field_validator("level", mode="before")
    @classmethod
    def validate_level(cls, v: str) -> str:
        """Ensure log level is uppercase and valid."""
        v = v.upper()
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v not in valid_levels:
            raise ValueError(f"Invalid log level: {v}. Must be one of {valid_levels}")
        return v

    @field_validator("file", "failures_file", mode="before")
    @classmethod
    def validate_paths(cls, v: Any) -> Path | None:
        """Convert string to Path."""
        if v is None:
            return None
        return Path(v) if isinstance(v, str) else v


class ReportingConfig(BaseModel):
    """Reporting configuration settings."""

    generate_summary: bool = Field(True, description="Generate summary report")
    top_n_skills: int = Field(20, ge=1, le=100, description="Top N skills in report")
    generate_charts: bool = Field(False, description="Generate visualizations")


class PipelineConfig(BaseModel):
    """Complete pipeline configuration."""

    input: InputConfig
    output: OutputConfig
    extraction: ExtractionConfig = Field(default_factory=ExtractionConfig)
    processing: ProcessingConfig = Field(default_factory=ProcessingConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    reporting: ReportingConfig = Field(default_factory=ReportingConfig)

    @model_validator(mode="after")
    def validate_config(self) -> "PipelineConfig":
        """Validate the complete configuration."""
        # Add any cross-field validation here
        return self


class ConfigLoader:
    """Configuration file loader.

    Loads and validates YAML configuration files.

    Attributes:
        config_path: Path to the configuration file.
        config: Loaded and validated configuration.

    Example:
        >>> loader = ConfigLoader("configs/config.yaml")
        >>> config = loader.load()
        >>> print(config.input.file_path)
    """

    def __init__(self, config_path: str | Path) -> None:
        """Initialize the config loader.

        Args:
            config_path: Path to the configuration file.
        """
        self.config_path = Path(config_path)
        self._config: PipelineConfig | None = None

    def load(self) -> PipelineConfig:
        """Load and validate configuration.

        Returns:
            Validated PipelineConfig instance.

        Raises:
            ConfigurationError: If loading or validation fails.
        """
        if self._config is not None:
            return self._config

        if not self.config_path.exists():
            raise ConfigurationError(f"Configuration file not found: {self.config_path}")

        try:
            with open(self.config_path, encoding="utf-8") as f:
                raw_config = yaml.safe_load(f)

            if raw_config is None:
                raise ConfigurationError("Configuration file is empty")

            self._config = PipelineConfig(**raw_config)
            return self._config

        except yaml.YAMLError as e:
            raise ConfigurationError(f"Invalid YAML syntax: {e}") from e
        except Exception as e:
            if isinstance(e, ConfigurationError):
                raise
            raise ConfigurationError(f"Configuration validation failed: {e}") from e

    @property
    def config(self) -> PipelineConfig:
        """Get loaded configuration, loading if necessary."""
        if self._config is None:
            return self.load()
        return self._config

    def validate_input_file(self) -> None:
        """Validate that the input file exists.

        Raises:
            ConfigurationError: If input file doesn't exist.
        """
        config = self.config
        if not config.input.file_path.exists():
            raise ConfigurationError(f"Input file not found: {config.input.file_path}")


def load_config(config_path: str | Path) -> PipelineConfig:
    """Load configuration from a YAML file.

    Convenience function for loading configuration.

    Args:
        config_path: Path to the configuration file.

    Returns:
        Validated PipelineConfig instance.

    Raises:
        ConfigurationError: If loading or validation fails.

    Example:
        >>> config = load_config("configs/config.yaml")
        >>> print(config.input.text_column)
        'jd'
    """
    loader = ConfigLoader(config_path)
    return loader.load()
