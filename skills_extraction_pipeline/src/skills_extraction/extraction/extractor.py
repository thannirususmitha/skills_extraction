"""
Skill Extractor
===============

Core skill extraction logic for identifying skills in job descriptions.

Usage:
    >>> from skills_extraction.extraction import SkillExtractor
    >>> extractor = SkillExtractor(skill_set, aliases)
    >>> skills = extractor.extract("Looking for Python developer")
"""

import re
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from skills_extraction.extraction.normalizer import normalize_skill, deduplicate_skills
from skills_extraction.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class SkillExtractor:
    """Extracts skills from text using pattern matching.

    Attributes:
        skill_set: Set of skills to search for (lowercase).
        aliases: Dict mapping aliases to canonical names.
        min_length: Minimum skill length to consider.
        case_sensitive: Whether to do case-sensitive matching.

    Example:
        >>> extractor = SkillExtractor({"python", "sql"}, {"js": "JavaScript"})
        >>> extractor.extract("Python and SQL developer")
        ['Python', 'SQL']
    """

    skill_set: set[str]
    aliases: dict[str, str] = field(default_factory=dict)
    min_length: int = 2
    case_sensitive: bool = False

    def extract(self, text: str) -> list[str]:
        """Extract skills from a text string.

        Args:
            text: Input text (should be pre-cleaned).

        Returns:
            List of extracted and normalized skills (deduplicated).
        """
        if not text or not self.skill_set:
            return []

        search_text = text if self.case_sensitive else text.lower()
        found_skills: list[str] = []

        # Check aliases first (abbreviations like 'js', 'ml')
        for alias, canonical in self.aliases.items():
            if len(alias) >= self.min_length and _find_skill_in_text(alias, search_text):
                found_skills.append(canonical)

        # Check full skill names
        for skill in self.skill_set:
            if len(skill) >= self.min_length and _find_skill_in_text(skill, search_text):
                normalized = normalize_skill(skill, self.aliases)
                found_skills.append(normalized)

        return deduplicate_skills(found_skills, case_sensitive=False)

    def extract_batch(
        self,
        df: pd.DataFrame,
        text_column: str,
        output_column: str = "extracted_skills",
        show_progress: bool = True,
    ) -> pd.DataFrame:
        """Extract skills from all rows in a DataFrame.

        Args:
            df: DataFrame to process.
            text_column: Name of column containing text.
            output_column: Name for output skills column.
            show_progress: Show progress for large datasets.

        Returns:
            DataFrame with new columns for extracted skills.
        """
        df = df.copy()
        total = len(df)

        if show_progress and total > 1000:
            logger.info(f"Extracting skills from {total} records...")

        # Apply extraction
        df[output_column] = df[text_column].apply(self.extract)

        # Add skill count column
        df["skill_count"] = df[output_column].apply(len)

        # Log summary
        total_skills = df["skill_count"].sum()
        avg_skills = df["skill_count"].mean()
        zero_skills = (df["skill_count"] == 0).sum()

        logger.info(
            "Extraction complete",
            total_skills=int(total_skills),
            avg_per_record=round(avg_skills, 1),
            records_with_no_skills=int(zero_skills),
        )

        return df


def _find_skill_in_text(skill: str, text: str) -> bool:
    """Check if a skill exists in text with word boundaries.

    Handles special characters in skills like C++, C#, .NET.

    Args:
        skill: Skill to search for.
        text: Text to search in.

    Returns:
        True if skill found, False otherwise.
    """
    skill_lower = skill.lower()

    # Special handling for skills with special characters
    if skill_lower in ["c++", "c#", ".net", ".net core", "asp.net"]:
        escaped = re.escape(skill_lower)
        pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
    elif "." in skill_lower and skill_lower.endswith(".js"):
        escaped = re.escape(skill_lower)
        pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
    else:
        escaped = re.escape(skill_lower)
        pattern = rf"\b{escaped}\b"

    try:
        return bool(re.search(pattern, text, re.IGNORECASE))
    except re.error:
        return skill_lower in text


def extract_skills(
    text: str,
    skill_set: set[str],
    aliases: dict[str, str],
    min_length: int = 2,
    case_sensitive: bool = False,
) -> list[str]:
    """Extract skills from a text string.

    Convenience function for one-off extractions.

    Args:
        text: Input text (should be pre-cleaned).
        skill_set: Set of skills to search for (lowercase).
        aliases: Dictionary mapping aliases to canonical names.
        min_length: Minimum skill length to consider.
        case_sensitive: Whether to do case-sensitive matching.

    Returns:
        List of extracted and normalized skills (deduplicated).

    Example:
        >>> skills = extract_skills(
        ...     "Looking for Python and JavaScript developer",
        ...     {"python", "javascript"},
        ...     {}
        ... )
        >>> print(skills)
        ['Python', 'JavaScript']
    """
    extractor = SkillExtractor(
        skill_set=skill_set,
        aliases=aliases,
        min_length=min_length,
        case_sensitive=case_sensitive,
    )
    return extractor.extract(text)


def extract_skills_batch(
    df: pd.DataFrame,
    text_column: str,
    skill_set: set[str],
    aliases: dict[str, str],
    output_column: str = "extracted_skills",
    min_length: int = 2,
    case_sensitive: bool = False,
    show_progress: bool = True,
) -> pd.DataFrame:
    """Extract skills from all rows in a DataFrame.

    Convenience function for batch extractions.

    Args:
        df: DataFrame to process.
        text_column: Name of column containing text.
        skill_set: Set of skills to search for.
        aliases: Dictionary mapping aliases to canonical names.
        output_column: Name for output skills column.
        min_length: Minimum skill length.
        case_sensitive: Case-sensitive matching.
        show_progress: Show progress for large datasets.

    Returns:
        DataFrame with new columns for extracted skills.
    """
    extractor = SkillExtractor(
        skill_set=skill_set,
        aliases=aliases,
        min_length=min_length,
        case_sensitive=case_sensitive,
    )
    return extractor.extract_batch(
        df,
        text_column=text_column,
        output_column=output_column,
        show_progress=show_progress,
    )


def filter_by_skill(
    df: pd.DataFrame,
    skills: list[str],
    skills_column: str = "extracted_skills",
    match_all: bool = False,
) -> pd.DataFrame:
    """Filter DataFrame to rows containing specific skills.

    Args:
        df: DataFrame with extracted skills.
        skills: List of skills to filter by.
        skills_column: Name of column containing skill lists.
        match_all: If True, row must have ALL skills. If False, ANY skill.

    Returns:
        Filtered DataFrame.
    """
    skills_lower = {s.lower() for s in skills}

    def has_skills(skill_list: Any) -> bool:
        if not isinstance(skill_list, list):
            return False
        row_skills = {s.lower() for s in skill_list}
        if match_all:
            return skills_lower.issubset(row_skills)
        return bool(skills_lower.intersection(row_skills))

    mask = df[skills_column].apply(has_skills)
    return df[mask].copy()
