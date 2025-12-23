"""
Custom Exceptions
=================

Custom exception classes for the skills extraction pipeline.

Exception Hierarchy:
    SkillsExtractionError (base)
    ├── ConfigurationError
    ├── FileReadError
    ├── ExtractionError
    └── ValidationError

Usage:
    >>> from skills_extraction.utils.exceptions import ConfigurationError
    >>> raise ConfigurationError("Invalid configuration", field="input.file_path")
"""

from typing import Any


class SkillsExtractionError(Exception):
    """Base exception for all skills extraction errors.

    All custom exceptions in this package inherit from this class,
    making it easy to catch all pipeline-related errors.

    Attributes:
        message: Human-readable error message.
        details: Additional error details as keyword arguments.

    Example:
        >>> try:
        ...     process_data()
        ... except SkillsExtractionError as e:
        ...     logger.error(f"Pipeline error: {e}")
    """

    def __init__(self, message: str, **details: Any) -> None:
        """Initialize the exception.

        Args:
            message: Human-readable error message.
            **details: Additional error details.
        """
        self.message = message
        self.details = details
        super().__init__(self._format_message())

    def _format_message(self) -> str:
        """Format the error message with details."""
        if not self.details:
            return self.message

        details_str = ", ".join(f"{k}={v!r}" for k, v in self.details.items())
        return f"{self.message} ({details_str})"


class ConfigurationError(SkillsExtractionError):
    """Raised when configuration is invalid or missing.

    Examples:
        - Configuration file not found
        - Invalid YAML syntax
        - Missing required field
        - Invalid field value

    Attributes:
        field: The configuration field that caused the error (if applicable).

    Example:
        >>> raise ConfigurationError("Missing required field", field="input.file_path")
    """

    def __init__(self, message: str, field: str | None = None, **details: Any) -> None:
        """Initialize the configuration error.

        Args:
            message: Error message.
            field: Configuration field that caused the error.
            **details: Additional error details.
        """
        if field:
            details["field"] = field
        super().__init__(message, **details)


class FileReadError(SkillsExtractionError):
    """Raised when file reading fails.

    Examples:
        - File not found
        - Permission denied
        - Encoding error
        - Unsupported format

    Attributes:
        file_path: Path to the file that caused the error.
        encoding: File encoding used (if applicable).

    Example:
        >>> raise FileReadError("File not found", file_path="/data/input.csv")
    """

    def __init__(
        self,
        message: str,
        file_path: str | None = None,
        encoding: str | None = None,
        **details: Any,
    ) -> None:
        """Initialize the file read error.

        Args:
            message: Error message.
            file_path: Path to the file.
            encoding: File encoding.
            **details: Additional error details.
        """
        if file_path:
            details["file_path"] = file_path
        if encoding:
            details["encoding"] = encoding
        super().__init__(message, **details)


class ExtractionError(SkillsExtractionError):
    """Raised when skill extraction fails.

    Examples:
        - Invalid text input
        - Pattern matching failure
        - Normalization error

    Attributes:
        row_id: ID of the row that caused the error (if applicable).
        skill: Skill that caused the error (if applicable).

    Example:
        >>> raise ExtractionError("Pattern matching failed", row_id="row_123")
    """

    def __init__(
        self,
        message: str,
        row_id: str | None = None,
        skill: str | None = None,
        **details: Any,
    ) -> None:
        """Initialize the extraction error.

        Args:
            message: Error message.
            row_id: Row identifier.
            skill: Skill that caused the error.
            **details: Additional error details.
        """
        if row_id:
            details["row_id"] = row_id
        if skill:
            details["skill"] = skill
        super().__init__(message, **details)


class ValidationError(SkillsExtractionError):
    """Raised when data validation fails.

    Examples:
        - Missing required column
        - Invalid data type
        - Schema validation failure

    Attributes:
        column: Column that failed validation (if applicable).
        expected: Expected value or type.
        actual: Actual value or type.

    Example:
        >>> raise ValidationError(
        ...     "Column not found",
        ...     column="jd",
        ...     expected="text column",
        ...     actual=None
        ... )
    """

    def __init__(
        self,
        message: str,
        column: str | None = None,
        expected: Any = None,
        actual: Any = None,
        **details: Any,
    ) -> None:
        """Initialize the validation error.

        Args:
            message: Error message.
            column: Column name.
            expected: Expected value.
            actual: Actual value.
            **details: Additional error details.
        """
        if column:
            details["column"] = column
        if expected is not None:
            details["expected"] = expected
        if actual is not None:
            details["actual"] = actual
        super().__init__(message, **details)


class OutputWriteError(SkillsExtractionError):
    """Raised when writing output fails.

    Examples:
        - Permission denied
        - Disk full
        - Invalid path

    Attributes:
        file_path: Path to the output file.

    Example:
        >>> raise OutputWriteError("Permission denied", file_path="/output/results.csv")
    """

    def __init__(
        self,
        message: str,
        file_path: str | None = None,
        **details: Any,
    ) -> None:
        """Initialize the output write error.

        Args:
            message: Error message.
            file_path: Output file path.
            **details: Additional error details.
        """
        if file_path:
            details["file_path"] = file_path
        super().__init__(message, **details)
