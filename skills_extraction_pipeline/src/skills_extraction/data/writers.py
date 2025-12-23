"""
File Writers
============

Handles writing extraction results to output files.

Usage:
    >>> from skills_extraction.data import write_results
    >>> write_results(df, output_path="output/results.csv")
"""

import json
from pathlib import Path
from typing import Any

import pandas as pd

from skills_extraction.utils.exceptions import OutputWriteError
from skills_extraction.utils.logger import get_logger

logger = get_logger(__name__)


def write_results(
    df: pd.DataFrame,
    output_path: str | Path,
    format: str = "csv",  # noqa: A002
    skills_column: str = "extracted_skills",
    skills_format: str = "comma",
    include_skill_count: bool = True,
) -> Path:
    """Write extraction results to file.

    Args:
        df: DataFrame with extracted skills.
        output_path: Path for output file.
        format: Output format ("csv" or "json").
        skills_column: Name of column with skill lists.
        skills_format: How to format skills ("comma" or "json").
        include_skill_count: Include skill count column.

    Returns:
        Path to the written file.

    Raises:
        OutputWriteError: If writing fails.
    """
    output_path = Path(output_path)

    # Format the results
    output_df = format_results(
        df,
        skills_column=skills_column,
        skills_format=skills_format,
        include_skill_count=include_skill_count,
    )

    # Write based on format
    if format == "csv":
        return write_csv(output_df, output_path)
    elif format == "json":
        return write_json(output_df, output_path)
    else:
        raise OutputWriteError(f"Unsupported output format: {format}")


def format_results(
    df: pd.DataFrame,
    skills_column: str = "extracted_skills",
    skills_format: str = "comma",
    include_skill_count: bool = True,
) -> pd.DataFrame:
    """Format extraction results for output.

    Args:
        df: DataFrame with extracted skills.
        skills_column: Name of column with skill lists.
        skills_format: How to format skills ("comma" or "json").
        include_skill_count: Include skill count column.

    Returns:
        Formatted DataFrame ready for output.
    """
    output_df = pd.DataFrame()

    # Add row ID
    if "row_id" in df.columns:
        output_df["row_id"] = df["row_id"]
    else:
        output_df["row_id"] = range(len(df))

    # Format skills
    if skills_format == "comma":
        output_df["extracted_skills"] = df[skills_column].apply(
            lambda x: ", ".join(x) if isinstance(x, list) else ""
        )
    elif skills_format == "json":
        output_df["extracted_skills"] = df[skills_column].apply(
            lambda x: json.dumps(x) if isinstance(x, list) else "[]"
        )
    else:
        output_df["extracted_skills"] = df[skills_column]

    # Add skill count
    if include_skill_count:
        if "skill_count" in df.columns:
            output_df["skill_count"] = df["skill_count"]
        else:
            output_df["skill_count"] = df[skills_column].apply(
                lambda x: len(x) if isinstance(x, list) else 0
            )

    return output_df


def write_csv(
    df: pd.DataFrame,
    output_path: Path,
    encoding: str = "utf-8",
) -> Path:
    """Write DataFrame to CSV file.

    Args:
        df: DataFrame to write.
        output_path: Path for output file.
        encoding: File encoding.

    Returns:
        Path to the written file.

    Raises:
        OutputWriteError: If writing fails.
    """
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False, encoding=encoding)
        logger.info("Results written", file=str(output_path), rows=len(df))
        return output_path

    except Exception as e:
        raise OutputWriteError(f"Failed to write CSV: {e}", file_path=str(output_path)) from e


def write_json(
    df: pd.DataFrame,
    output_path: Path,
    orient: str = "records",
    indent: int = 2,
) -> Path:
    """Write DataFrame to JSON file.

    Args:
        df: DataFrame to write.
        output_path: Path for output file.
        orient: JSON orientation.
        indent: JSON indentation.

    Returns:
        Path to the written file.

    Raises:
        OutputWriteError: If writing fails.
    """
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Convert skills back to lists if they were JSON strings
        df_copy = df.copy()
        if "extracted_skills" in df_copy.columns:
            df_copy["extracted_skills"] = df_copy["extracted_skills"].apply(
                lambda x: json.loads(x) if isinstance(x, str) and x.startswith("[") else x
            )

        df_copy.to_json(
            output_path,
            orient=orient,
            indent=indent,
            force_ascii=False,
        )

        logger.info("Results written", file=str(output_path), rows=len(df))
        return output_path

    except Exception as e:
        raise OutputWriteError(f"Failed to write JSON: {e}", file_path=str(output_path)) from e


def write_summary_report(
    df: pd.DataFrame,
    output_path: str | Path,
    top_n_skills: int = 20,
) -> Path:
    """Write a summary report of extraction results.

    Args:
        df: DataFrame with extracted skills.
        output_path: Path for output file.
        top_n_skills: Number of top skills to include.

    Returns:
        Path to the written file.
    """
    from skills_extraction.analytics.statistics import get_skills_summary, get_skill_frequencies

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    summary = get_skills_summary(df)
    frequencies = get_skill_frequencies(df, top_n=top_n_skills)

    report_lines = [
        "=" * 60,
        "SKILLS EXTRACTION SUMMARY REPORT",
        "=" * 60,
        "",
        "OVERVIEW",
        "-" * 40,
    ]

    for key, value in summary.items():
        report_lines.append(f"  {key.replace('_', ' ').title()}: {value}")

    report_lines.extend([
        "",
        f"TOP {top_n_skills} SKILLS",
        "-" * 40,
    ])

    for i, (skill, count) in enumerate(frequencies.items(), 1):
        report_lines.append(f"  {i:2}. {skill}: {count}")

    report_lines.extend(["", "=" * 60])

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    logger.info("Summary report written", file=str(output_path))
    return output_path


def write_failed_records(
    failed_records: list[dict[str, Any]],
    output_path: str | Path,
) -> Path | None:
    """Write failed records to a CSV file.

    Args:
        failed_records: List of failed record dictionaries.
        output_path: Path for output file.

    Returns:
        Path to the written file, or None if no failures.
    """
    if not failed_records:
        logger.info("No failed records to write")
        return None

    output_path = Path(output_path)

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame(failed_records)
        df.to_csv(output_path, index=False)
        logger.warning("Failed records written", file=str(output_path), count=len(failed_records))
        return output_path

    except Exception as e:
        logger.error(f"Failed to write failed records: {e}")
        return None
