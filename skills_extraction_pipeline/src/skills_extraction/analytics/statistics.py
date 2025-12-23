"""
Statistics
==========

Statistical analysis of extraction results.

Usage:
    >>> from skills_extraction.analytics import get_skills_summary
    >>> summary = get_skills_summary(df)
"""

from collections import Counter
from typing import Any

import pandas as pd


def get_skills_summary(
    df: pd.DataFrame,
    skills_column: str = "extracted_skills",
) -> dict[str, Any]:
    """Get summary statistics for extracted skills.

    Args:
        df: DataFrame with extracted skills.
        skills_column: Name of column containing skill lists.

    Returns:
        Dictionary with summary statistics.

    Example:
        >>> summary = get_skills_summary(df)
        >>> print(summary["total_records"])
    """
    total_records = len(df)

    if skills_column not in df.columns:
        return {
            "total_records": total_records,
            "total_skills_extracted": 0,
            "unique_skills": 0,
            "avg_skills_per_record": 0.0,
            "max_skills_per_record": 0,
            "min_skills_per_record": 0,
            "records_with_skills": 0,
            "records_without_skills": total_records,
        }

    # Calculate skill counts
    if "skill_count" in df.columns:
        skill_counts = df["skill_count"]
    else:
        skill_counts = df[skills_column].apply(
            lambda x: len(x) if isinstance(x, list) else 0
        )

    # Get all unique skills
    all_skills: list[str] = []
    for skills in df[skills_column]:
        if isinstance(skills, list):
            all_skills.extend(skills)

    unique_skills = len(set(s.lower() for s in all_skills))

    return {
        "total_records": total_records,
        "total_skills_extracted": int(skill_counts.sum()),
        "unique_skills": unique_skills,
        "avg_skills_per_record": round(skill_counts.mean(), 2),
        "max_skills_per_record": int(skill_counts.max()),
        "min_skills_per_record": int(skill_counts.min()),
        "records_with_skills": int((skill_counts > 0).sum()),
        "records_without_skills": int((skill_counts == 0).sum()),
    }


def get_skill_frequencies(
    df: pd.DataFrame,
    skills_column: str = "extracted_skills",
    top_n: int | None = None,
    normalize: bool = False,
) -> dict[str, int | float]:
    """Get frequency count of each skill.

    Args:
        df: DataFrame with extracted skills.
        skills_column: Name of column containing skill lists.
        top_n: Return only top N skills (None for all).
        normalize: Return percentages instead of counts.

    Returns:
        Dictionary mapping skills to their frequencies.

    Example:
        >>> freq = get_skill_frequencies(df, top_n=10)
        >>> for skill, count in freq.items():
        ...     print(f"{skill}: {count}")
    """
    # Collect all skills
    all_skills: list[str] = []
    for skills in df[skills_column]:
        if isinstance(skills, list):
            all_skills.extend(skills)

    # Count frequencies
    counter = Counter(all_skills)

    # Get top N if specified
    if top_n:
        items = counter.most_common(top_n)
    else:
        items = counter.most_common()

    # Normalize if requested
    if normalize and all_skills:
        total = len(all_skills)
        return {skill: round(count / total * 100, 2) for skill, count in items}

    return dict(items)


def get_skills_by_category(
    df: pd.DataFrame,
    categories: dict[str, list[str]],
    skills_column: str = "extracted_skills",
) -> dict[str, dict[str, int]]:
    """Group extracted skills by category.

    Args:
        df: DataFrame with extracted skills.
        categories: Dictionary mapping category names to skill lists.
        skills_column: Name of column containing skill lists.

    Returns:
        Dictionary mapping categories to skill frequencies.
    """
    # Get all skill frequencies
    frequencies = get_skill_frequencies(df, skills_column)

    # Create lowercase mapping for categories
    category_mapping: dict[str, str] = {}
    for category, skills in categories.items():
        for skill in skills:
            category_mapping[skill.lower()] = category

    # Group by category
    result: dict[str, dict[str, int]] = {cat: {} for cat in categories}
    result["uncategorized"] = {}

    for skill, count in frequencies.items():
        skill_lower = skill.lower()
        category = category_mapping.get(skill_lower, "uncategorized")

        if category not in result:
            result[category] = {}

        result[category][skill] = count

    # Remove empty categories
    return {k: v for k, v in result.items() if v}


def get_skill_cooccurrence(
    df: pd.DataFrame,
    skills_column: str = "extracted_skills",
    top_n: int = 20,
) -> dict[tuple[str, str], int]:
    """Get skill co-occurrence matrix.

    Args:
        df: DataFrame with extracted skills.
        skills_column: Name of column containing skill lists.
        top_n: Number of top skill pairs to return.

    Returns:
        Dictionary mapping skill pairs to co-occurrence counts.
    """
    cooccurrence: Counter[tuple[str, str]] = Counter()

    for skills in df[skills_column]:
        if isinstance(skills, list) and len(skills) >= 2:
            # Get all pairs (sorted to avoid duplicates)
            for i, skill1 in enumerate(skills):
                for skill2 in skills[i + 1 :]:
                    pair = tuple(sorted([skill1, skill2]))
                    cooccurrence[pair] += 1

    return dict(cooccurrence.most_common(top_n))


def get_extraction_quality_metrics(
    df: pd.DataFrame,
    skills_column: str = "extracted_skills",
) -> dict[str, float]:
    """Calculate extraction quality metrics.

    Args:
        df: DataFrame with extracted skills.
        skills_column: Name of column containing skill lists.

    Returns:
        Dictionary with quality metrics.
    """
    total = len(df)
    if total == 0:
        return {
            "coverage_rate": 0.0,
            "avg_skills_per_record": 0.0,
            "skill_diversity": 0.0,
        }

    # Calculate skill counts
    skill_counts = df[skills_column].apply(lambda x: len(x) if isinstance(x, list) else 0)

    # Coverage rate (% of records with at least one skill)
    coverage_rate = (skill_counts > 0).sum() / total * 100

    # Average skills per record
    avg_skills = skill_counts.mean()

    # Skill diversity (unique skills / total skills)
    all_skills: list[str] = []
    for skills in df[skills_column]:
        if isinstance(skills, list):
            all_skills.extend(skills)

    total_skills = len(all_skills)
    unique_skills = len(set(s.lower() for s in all_skills))
    diversity = unique_skills / total_skills * 100 if total_skills > 0 else 0

    return {
        "coverage_rate": round(coverage_rate, 2),
        "avg_skills_per_record": round(avg_skills, 2),
        "skill_diversity": round(diversity, 2),
    }
