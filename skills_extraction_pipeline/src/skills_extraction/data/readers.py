"""
File Readers
============

Handles reading input files (CSV, Excel) with encoding detection
and error handling.

Usage:
    >>> from skills_extraction.data import read_file
    >>> df = read_file("data/jobs.csv")
"""

from pathlib import Path
from typing import Any

import pandas as pd

from skills_extraction.utils.exceptions import FileReadError
from skills_extraction.utils.logger import get_logger

logger = get_logger(__name__)

# Supported file extensions
SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}

# Encoding fallback order
ENCODING_FALLBACKS = ["utf-8", "latin-1", "cp1252", "iso-8859-1"]


def read_file(
    file_path: str | Path,
    encoding: str = "utf-8",
    **kwargs: Any,
) -> pd.DataFrame:
    """Read a data file (CSV or Excel) into a DataFrame.

    Automatically detects file type based on extension and handles
    encoding issues gracefully.

    Args:
        file_path: Path to the input file.
        encoding: Text encoding for CSV files.
        **kwargs: Additional arguments passed to pandas.

    Returns:
        DataFrame containing the file data.

    Raises:
        FileReadError: If file cannot be read.

    Example:
        >>> df = read_file("data/jobs.csv")
        >>> df = read_file("data/jobs.xlsx")
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileReadError("File not found", file_path=str(file_path))

    suffix = file_path.suffix.lower()

    if suffix not in SUPPORTED_EXTENSIONS:
        raise FileReadError(
            f"Unsupported file format: {suffix}",
            file_path=str(file_path),
            supported=list(SUPPORTED_EXTENSIONS),
        )

    try:
        if suffix == ".csv":
            df = read_csv(file_path, encoding=encoding, **kwargs)
        else:
            df = read_excel(file_path, **kwargs)

        logger.info(
            "File read successfully",
            file=file_path.name,
            rows=len(df),
            columns=len(df.columns),
        )
        return df

    except FileReadError:
        raise
    except Exception as e:
        raise FileReadError(f"Failed to read file: {e}", file_path=str(file_path)) from e


def read_csv(
    file_path: Path,
    encoding: str = "utf-8",
    **kwargs: Any,
) -> pd.DataFrame:
    """Read a CSV file with automatic encoding fallback.

    Tries the specified encoding first, then falls back to common
    alternatives if that fails.

    Args:
        file_path: Path to the CSV file.
        encoding: Primary encoding to try.
        **kwargs: Additional arguments for pandas.read_csv().

    Returns:
        DataFrame containing CSV data.

    Raises:
        FileReadError: If file cannot be read with any encoding.
    """
    # Build encoding list with primary first
    encodings_to_try = [encoding] + [e for e in ENCODING_FALLBACKS if e != encoding]

    last_error: Exception | None = None

    for enc in encodings_to_try:
        try:
            df = pd.read_csv(
                file_path,
                encoding=enc,
                low_memory=False,
                **kwargs,
            )

            if enc != encoding:
                logger.warning(
                    "Used fallback encoding",
                    requested=encoding,
                    used=enc,
                )

            return df

        except UnicodeDecodeError as e:
            last_error = e
            logger.debug(f"Encoding {enc} failed, trying next...")
            continue
        except Exception as e:
            raise FileReadError(f"CSV read error: {e}", file_path=str(file_path)) from e

    raise FileReadError(
        f"Failed to read CSV with any encoding: {last_error}",
        file_path=str(file_path),
        encoding=encoding,
    )


def read_excel(
    file_path: Path,
    sheet_name: str | int | None = 0,
    **kwargs: Any,
) -> pd.DataFrame:
    """Read an Excel file (.xlsx or .xls).

    Args:
        file_path: Path to the Excel file.
        sheet_name: Name or index of sheet to read (default: first sheet).
        **kwargs: Additional arguments for pandas.read_excel().

    Returns:
        DataFrame containing Excel data.

    Raises:
        FileReadError: If file cannot be read.
    """
    try:
        suffix = file_path.suffix.lower()
        engine = "openpyxl" if suffix == ".xlsx" else "xlrd"

        df = pd.read_excel(
            file_path,
            sheet_name=sheet_name,
            engine=engine,
            **kwargs,
        )

        return df

    except ImportError as e:
        if "openpyxl" in str(e):
            raise FileReadError(
                "Missing openpyxl library for .xlsx files. "
                "Install with: pip install openpyxl",
                file_path=str(file_path),
            ) from e
        if "xlrd" in str(e):
            raise FileReadError(
                "Missing xlrd library for .xls files. "
                "Install with: pip install xlrd",
                file_path=str(file_path),
            ) from e
        raise
    except Exception as e:
        raise FileReadError(f"Excel read error: {e}", file_path=str(file_path)) from e


def validate_columns(
    df: pd.DataFrame,
    text_column: str,
    id_column: str | None = None,
) -> tuple[str, str | None]:
    """Validate that required columns exist in the DataFrame.

    Args:
        df: DataFrame to validate.
        text_column: Name of column containing text.
        id_column: Name of column containing IDs (optional).

    Returns:
        Tuple of (validated_text_column, validated_id_column).

    Raises:
        FileReadError: If text_column doesn't exist.
    """
    if text_column not in df.columns:
        available = ", ".join(df.columns.tolist()[:10])
        if len(df.columns) > 10:
            available += f", ... ({len(df.columns) - 10} more)"

        raise FileReadError(
            f"Text column '{text_column}' not found in data",
            available_columns=available,
        )

    validated_id_column = None
    if id_column and id_column in df.columns:
        validated_id_column = id_column
        logger.info(f"Using '{id_column}' as ID column")
    elif id_column:
        logger.warning(f"ID column '{id_column}' not found. Using auto-generated IDs.")

    return text_column, validated_id_column


def handle_missing_data(
    df: pd.DataFrame,
    text_column: str,
    skip_empty: bool = True,
) -> tuple[pd.DataFrame, int]:
    """Handle rows with empty or null text.

    Args:
        df: DataFrame to process.
        text_column: Name of the text column.
        skip_empty: If True, remove empty rows.

    Returns:
        Tuple of (processed DataFrame, count of empty rows).
    """
    empty_mask = df[text_column].isna() | (df[text_column].astype(str).str.strip() == "")
    empty_count = int(empty_mask.sum())

    if empty_count > 0:
        if skip_empty:
            df = df[~empty_mask].copy()
            logger.warning(f"Skipped {empty_count} rows with empty text")
        else:
            logger.warning(f"Found {empty_count} rows with empty text")

    return df, empty_count


def add_row_ids(
    df: pd.DataFrame,
    id_column: str | None = None,
    prefix: str = "row_",
) -> pd.DataFrame:
    """Add or validate row ID column.

    Args:
        df: DataFrame to process.
        id_column: Existing ID column name (optional).
        prefix: Prefix for auto-generated IDs.

    Returns:
        DataFrame with 'row_id' column.
    """
    df = df.copy()

    if id_column and id_column in df.columns:
        df["row_id"] = df[id_column].astype(str)
    else:
        df["row_id"] = [f"{prefix}{i}" for i in range(len(df))]

    return df


def get_file_info(file_path: str | Path) -> dict[str, Any]:
    """Get information about a data file.

    Args:
        file_path: Path to the file.

    Returns:
        Dictionary with file information.
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileReadError("File not found", file_path=str(file_path))

    info: dict[str, Any] = {
        "path": str(file_path),
        "name": file_path.name,
        "extension": file_path.suffix,
        "size_bytes": file_path.stat().st_size,
        "size_mb": round(file_path.stat().st_size / (1024 * 1024), 2),
    }

    try:
        if file_path.suffix.lower() == ".csv":
            df_header = pd.read_csv(file_path, nrows=0)
            info["columns"] = df_header.columns.tolist()

            with open(file_path, encoding="utf-8", errors="ignore") as f:
                info["row_count"] = sum(1 for _ in f) - 1
        else:
            df_header = pd.read_excel(file_path, nrows=0)
            info["columns"] = df_header.columns.tolist()
            info["row_count"] = "Unknown (Excel)"

    except Exception as e:
        info["columns"] = f"Error: {e}"
        info["row_count"] = "Unknown"

    return info
