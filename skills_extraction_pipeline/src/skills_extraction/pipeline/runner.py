"""
Pipeline Runner
===============

Handles pipeline execution and result tracking.

Usage:
    >>> from skills_extraction.pipeline import PipelineRunner
    >>> runner = PipelineRunner(config_path="configs/config.yaml")
    >>> result = runner.run()
"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class PipelineResult:
    """Container for pipeline execution results.

    Attributes:
        success: Whether pipeline completed successfully.
        records_processed: Number of records processed.
        total_skills: Total skills extracted across all records.
        unique_skills: Number of unique skills found.
        output_file: Path to output file (if written).
        elapsed_seconds: Total execution time.
        errors: List of error messages.
        metadata: Additional metadata.
    """

    success: bool = False
    records_processed: int = 0
    total_skills: int = 0
    unique_skills: int = 0
    output_file: Path | None = None
    elapsed_seconds: float = 0.0
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "records_processed": self.records_processed,
            "total_skills": self.total_skills,
            "unique_skills": self.unique_skills,
            "output_file": str(self.output_file) if self.output_file else None,
            "elapsed_seconds": round(self.elapsed_seconds, 2),
            "errors": self.errors,
            "metadata": self.metadata,
        }

    def __str__(self) -> str:
        """String representation of results."""
        status = "SUCCESS" if self.success else "FAILED"
        lines = [
            f"Pipeline Result: {status}",
            f"  Records processed: {self.records_processed:,}",
            f"  Total skills: {self.total_skills:,}",
            f"  Unique skills: {self.unique_skills:,}",
            f"  Elapsed time: {self.elapsed_seconds:.2f}s",
        ]
        if self.output_file:
            lines.append(f"  Output file: {self.output_file}")
        if self.errors:
            lines.append(f"  Errors: {len(self.errors)}")
        return "\n".join(lines)


@dataclass
class PipelineRunner:
    """Runner for executing the extraction pipeline.

    Provides a simple interface for running the pipeline
    with various configurations.

    Attributes:
        config_path: Path to configuration file.
        verbose: Enable verbose output.

    Example:
        >>> runner = PipelineRunner("configs/config.yaml")
        >>> result = runner.run()
        >>> print(result)
    """

    config_path: str | Path
    verbose: bool = False

    def run(
        self,
        input_path: str | Path | None = None,
        preview: bool = False,
        limit: int | None = None,
    ) -> PipelineResult:
        """Execute the pipeline.

        Args:
            input_path: Override input file path.
            preview: If True, don't write output.
            limit: Limit records to process.

        Returns:
            PipelineResult with execution results.
        """
        from skills_extraction.pipeline.pipeline import ExtractionPipeline
        from skills_extraction.utils.logger import setup_logging

        # Setup logging
        log_level = "DEBUG" if self.verbose else "INFO"
        setup_logging(level=log_level)

        # Create and run pipeline
        pipeline = ExtractionPipeline.from_config(self.config_path)
        return pipeline.run(
            input_path=input_path,
            preview=preview,
            limit=limit,
        )

    def validate_config(self) -> bool:
        """Validate the configuration file.

        Returns:
            True if configuration is valid.

        Raises:
            ConfigurationError: If configuration is invalid.
        """
        from skills_extraction.config.loader import load_config

        load_config(self.config_path)
        return True

    def get_file_info(self) -> dict[str, Any]:
        """Get information about the input file.

        Returns:
            Dictionary with file information.
        """
        from skills_extraction.config.loader import load_config
        from skills_extraction.data.readers import get_file_info

        config = load_config(self.config_path)
        return get_file_info(config.input.file_path)


def create_run_metadata() -> dict[str, Any]:
    """Create metadata for a pipeline run.

    Returns:
        Dictionary with run metadata.
    """
    return {
        "timestamp": datetime.now().isoformat(),
        "python_version": _get_python_version(),
        "package_version": _get_package_version(),
    }


def _get_python_version() -> str:
    """Get Python version string."""
    import sys

    return f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"


def _get_package_version() -> str:
    """Get package version."""
    try:
        from skills_extraction import __version__

        return __version__
    except ImportError:
        return "unknown"
