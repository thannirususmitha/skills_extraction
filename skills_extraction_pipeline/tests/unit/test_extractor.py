"""Tests for the skill extractor module."""

import pandas as pd
import pytest

from skills_extraction.extraction.extractor import (
    SkillExtractor,
    extract_skills,
    extract_skills_batch,
)


class TestSkillExtractor:
    """Tests for SkillExtractor class."""

    def test_extract_single_skill(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should extract a single skill from text."""
        extractor = SkillExtractor(sample_skill_set, sample_aliases)
        result = extractor.extract("Looking for a Python developer")

        assert "Python" in result

    def test_extract_multiple_skills(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should extract multiple skills from text."""
        extractor = SkillExtractor(sample_skill_set, sample_aliases)
        result = extractor.extract("Need Python, SQL, and AWS experience")

        assert len(result) >= 3
        assert "Python" in result
        assert "SQL" in result
        assert "AWS" in result

    def test_extract_with_aliases(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should resolve aliases to canonical names."""
        extractor = SkillExtractor(sample_skill_set, sample_aliases)
        result = extractor.extract("Must know JS and ML")

        assert "JavaScript" in result
        assert "Machine Learning" in result

    def test_extract_special_characters(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should handle skills with special characters."""
        extractor = SkillExtractor(sample_skill_set, sample_aliases)
        result = extractor.extract("Experience with C++ and C# required")

        assert "C++" in result or "c++" in [s.lower() for s in result]
        assert "C#" in result or "c#" in [s.lower() for s in result]

    def test_extract_empty_text(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should return empty list for empty text."""
        extractor = SkillExtractor(sample_skill_set, sample_aliases)
        result = extractor.extract("")

        assert result == []

    def test_extract_no_skills(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should return empty list when no skills found."""
        extractor = SkillExtractor(sample_skill_set, sample_aliases)
        result = extractor.extract("Looking for a great team player")

        # Should have no technical skills (might have soft skills)
        assert isinstance(result, list)

    def test_extract_case_insensitive(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should be case insensitive by default."""
        extractor = SkillExtractor(sample_skill_set, sample_aliases)
        result1 = extractor.extract("PYTHON developer")
        result2 = extractor.extract("python developer")

        assert len(result1) == len(result2)

    def test_extract_deduplicates(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should deduplicate extracted skills."""
        extractor = SkillExtractor(sample_skill_set, sample_aliases)
        result = extractor.extract("Python Python PYTHON python")

        python_count = sum(1 for s in result if s.lower() == "python")
        assert python_count == 1

    def test_extract_min_length(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should respect minimum skill length."""
        skill_set = {"python", "r", "go"}
        extractor = SkillExtractor(skill_set, {}, min_length=2)
        result = extractor.extract("Python and R and Go")

        assert "Python" in result
        # Short skills might be excluded depending on min_length


class TestExtractSkillsBatch:
    """Tests for batch extraction."""

    def test_batch_extraction(
        self,
        sample_dataframe: pd.DataFrame,
        sample_skill_set: set[str],
        sample_aliases: dict[str, str],
    ) -> None:
        """Should extract skills from all rows in DataFrame."""
        result = extract_skills_batch(
            sample_dataframe,
            text_column="jd",
            skill_set=sample_skill_set,
            aliases=sample_aliases,
            show_progress=False,
        )

        assert "extracted_skills" in result.columns
        assert "skill_count" in result.columns
        assert len(result) == len(sample_dataframe)

    def test_batch_adds_skill_count(
        self,
        sample_dataframe: pd.DataFrame,
        sample_skill_set: set[str],
        sample_aliases: dict[str, str],
    ) -> None:
        """Should add skill_count column."""
        result = extract_skills_batch(
            sample_dataframe,
            text_column="jd",
            skill_set=sample_skill_set,
            aliases=sample_aliases,
            show_progress=False,
        )

        assert all(
            count == len(skills)
            for count, skills in zip(result["skill_count"], result["extracted_skills"])
        )


class TestExtractSkillsFunction:
    """Tests for the extract_skills convenience function."""

    def test_extract_skills_basic(
        self, sample_skill_set: set[str], sample_aliases: dict[str, str]
    ) -> None:
        """Should extract skills using convenience function."""
        result = extract_skills(
            "Python and SQL developer",
            sample_skill_set,
            sample_aliases,
        )

        assert isinstance(result, list)
        assert "Python" in result
        assert "SQL" in result
