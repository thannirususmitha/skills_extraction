"""
Text Cleaner
============

Text preprocessing and normalization for job descriptions.

Features:
    - HTML tag removal
    - Special character handling (preserves C++, C#, .NET)
    - Whitespace normalization
    - Batch processing for DataFrames

Usage:
    >>> from skills_extraction.features import clean_text, clean_column
    >>> cleaned = clean_text("Job requires <b>Python</b> & C++!")
    >>> df = clean_column(df, "job_description")
"""

import html
import re
from typing import Any

import pandas as pd

from skills_extraction.utils.logger import get_logger

logger = get_logger(__name__)

# Skills that contain special characters and should be preserved
SPECIAL_SKILLS = [
    "c++",
    "c#",
    ".net",
    ".net core",
    "asp.net",
    "node.js",
    "vue.js",
    "react.js",
    "next.js",
    "nuxt.js",
    "express.js",
    "d3.js",
    "three.js",
    "chart.js",
    "socket.io",
    "f#",
    "objective-c",
]

# Placeholder mapping for special skills
SKILL_PLACEHOLDERS = {skill: f"__SKILL_{i}__" for i, skill in enumerate(SPECIAL_SKILLS)}


def clean_text(
    text: str | None,
    lowercase: bool = True,
    remove_html: bool = True,
    normalize_whitespace: bool = True,
    preserve_special_skills: bool = True,
) -> str:
    """Clean and normalize a single text string.

    Args:
        text: Input text to clean.
        lowercase: Convert to lowercase.
        remove_html: Remove HTML tags.
        normalize_whitespace: Normalize whitespace.
        preserve_special_skills: Preserve skills like C++, C#.

    Returns:
        Cleaned text string.

    Example:
        >>> clean_text("Looking for <b>Python</b> & C++ developer!")
        'looking for python and c++ developer'
    """
    if text is None or pd.isna(text):
        return ""

    text = str(text)

    if not text.strip():
        return ""

    # Preserve special skills by replacing with placeholders
    preserved: dict[str, str] = {}
    if preserve_special_skills:
        text_lower = text.lower()
        for skill, placeholder in SKILL_PLACEHOLDERS.items():
            if skill in text_lower:
                pattern = re.compile(re.escape(skill), re.IGNORECASE)
                match = pattern.search(text)
                if match:
                    preserved[placeholder] = skill
                    text = pattern.sub(placeholder, text)

    # Remove HTML tags
    if remove_html:
        text = _remove_html_tags(text)

    # Decode HTML entities
    text = html.unescape(text)

    # Convert to lowercase
    if lowercase:
        text = text.lower()

    # Normalize special characters
    text = _normalize_special_chars(text)

    # Normalize whitespace
    if normalize_whitespace:
        text = _normalize_spaces(text)

    # Restore special skills
    if preserve_special_skills:
        for placeholder, skill in preserved.items():
            text = text.replace(placeholder.lower(), skill)

    return text.strip()


def _remove_html_tags(text: str) -> str:
    """Remove HTML tags from text."""
    # Remove HTML comments
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)

    # Remove script and style content
    text = re.sub(r"<script[^>]*>.*?</script>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)

    # Convert block elements to spaces
    block_elements = ["p", "div", "br", "li", "tr", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6"]
    for elem in block_elements:
        text = re.sub(rf"</?{elem}[^>]*>", " ", text, flags=re.IGNORECASE)

    # Remove remaining HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    return text


def _normalize_special_chars(text: str) -> str:
    """Normalize special characters while preserving meaningful ones."""
    # Replace bullet points with spaces
    text = re.sub(r"[•·▪►◦‣⁃]", " ", text)

    # Replace dashes between words with spaces
    text = re.sub(r"\s*[-–—_]+\s*", " ", text)

    # Replace multiple punctuation with single
    text = re.sub(r"[.!?]+", ".", text)
    text = re.sub(r",+", ",", text)

    # Replace & with 'and'
    text = re.sub(r"\s*&\s*", " and ", text)

    # Remove other special characters (keep +, #, . for skills)
    text = re.sub(r"[^\w\s.,;:!?'+#/@-]", " ", text)

    return text


def _normalize_spaces(text: str) -> str:
    """Normalize whitespace in text."""
    # Replace all whitespace with single space
    text = re.sub(r"\s+", " ", text)

    # Fix spacing around punctuation
    text = re.sub(r"\s*([.,;:!?])\s*", r"\1 ", text)
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)

    return text.strip()


def clean_column(
    df: pd.DataFrame,
    column_name: str,
    output_column: str | None = None,
    **kwargs: Any,
) -> pd.DataFrame:
    """Apply text cleaning to a DataFrame column.

    Args:
        df: DataFrame to process.
        column_name: Name of column to clean.
        output_column: Name for cleaned column (default: overwrites original).
        **kwargs: Arguments passed to clean_text().

    Returns:
        DataFrame with cleaned column.

    Example:
        >>> df = clean_column(df, "job_description")
        >>> df = clean_column(df, "raw_text", output_column="cleaned_text")
    """
    df = df.copy()

    if column_name not in df.columns:
        raise ValueError(f"Column '{column_name}' not found in DataFrame")

    out_col = output_column or column_name
    total = len(df)

    if total > 1000:
        logger.info(f"Cleaning {total} records...")

    df[out_col] = df[column_name].apply(lambda x: clean_text(x, **kwargs))

    empty_count = (df[out_col] == "").sum()
    if empty_count > 0:
        logger.warning(f"{empty_count} records produced empty text after cleaning")

    return df


def extract_sentences(text: str) -> list[str]:
    """Split text into sentences.

    Args:
        text: Input text.

    Returns:
        List of sentences.
    """
    if not text:
        return []

    sentences = re.split(r"[.!?]+", text)
    return [s.strip() for s in sentences if s.strip()]


def get_text_stats(text: str) -> dict[str, int | float]:
    """Get basic statistics about a text.

    Args:
        text: Input text.

    Returns:
        Dictionary with text statistics.
    """
    if not text:
        return {
            "char_count": 0,
            "word_count": 0,
            "sentence_count": 0,
            "avg_word_length": 0.0,
        }

    words = text.split()
    sentences = extract_sentences(text)

    return {
        "char_count": len(text),
        "word_count": len(words),
        "sentence_count": len(sentences),
        "avg_word_length": round(sum(len(w) for w in words) / max(len(words), 1), 1),
    }
