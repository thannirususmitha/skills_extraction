"""Tests for the text cleaner module."""

import pandas as pd
import pytest

from skills_extraction.features.text_cleaner import (
    clean_text,
    clean_column,
    extract_sentences,
    get_text_stats,
)


class TestCleanText:
    """Tests for clean_text function."""

    def test_clean_basic_text(self) -> None:
        """Should clean basic text."""
        result = clean_text("Hello World!")
        assert result == "hello world."

    def test_clean_html_tags(self) -> None:
        """Should remove HTML tags."""
        result = clean_text("<p>Hello</p> <b>World</b>")
        assert "<p>" not in result
        assert "<b>" not in result
        assert "hello" in result.lower()
        assert "world" in result.lower()

    def test_clean_preserves_special_skills(self) -> None:
        """Should preserve special skills like C++."""
        result = clean_text("Experience with C++ and .NET")
        assert "c++" in result.lower()
        assert ".net" in result.lower()

    def test_clean_empty_string(self) -> None:
        """Should handle empty string."""
        result = clean_text("")
        assert result == ""

    def test_clean_none(self) -> None:
        """Should handle None."""
        result = clean_text(None)
        assert result == ""

    def test_clean_whitespace_only(self) -> None:
        """Should handle whitespace-only string."""
        result = clean_text("   \n\t  ")
        assert result == ""

    def test_clean_normalizes_whitespace(self) -> None:
        """Should normalize multiple whitespaces."""
        result = clean_text("Hello    World   !")
        assert "  " not in result

    def test_clean_converts_ampersand(self) -> None:
        """Should convert & to 'and'."""
        result = clean_text("Python & SQL")
        assert "and" in result.lower()

    def test_clean_removes_bullet_points(self) -> None:
        """Should remove bullet point characters."""
        result = clean_text("• Item 1 • Item 2")
        assert "•" not in result


class TestCleanColumn:
    """Tests for clean_column function."""

    def test_clean_column_basic(self) -> None:
        """Should clean a DataFrame column."""
        df = pd.DataFrame({"text": ["Hello <b>World</b>", "Python & SQL"]})
        result = clean_column(df, "text")

        assert "text" in result.columns
        assert "<b>" not in result["text"].iloc[0]

    def test_clean_column_output_column(self) -> None:
        """Should create new output column."""
        df = pd.DataFrame({"text": ["Hello World"]})
        result = clean_column(df, "text", output_column="cleaned")

        assert "cleaned" in result.columns
        assert "text" in result.columns

    def test_clean_column_missing_raises(self) -> None:
        """Should raise error for missing column."""
        df = pd.DataFrame({"other": ["Hello"]})

        with pytest.raises(ValueError, match="not found"):
            clean_column(df, "text")


class TestExtractSentences:
    """Tests for extract_sentences function."""

    def test_extract_sentences_basic(self) -> None:
        """Should split text into sentences."""
        result = extract_sentences("Hello. World! How are you?")
        assert len(result) == 3

    def test_extract_sentences_empty(self) -> None:
        """Should handle empty text."""
        result = extract_sentences("")
        assert result == []


class TestGetTextStats:
    """Tests for get_text_stats function."""

    def test_get_stats_basic(self) -> None:
        """Should return text statistics."""
        result = get_text_stats("Hello world. How are you?")

        assert "char_count" in result
        assert "word_count" in result
        assert "sentence_count" in result
        assert "avg_word_length" in result
        assert result["word_count"] == 5

    def test_get_stats_empty(self) -> None:
        """Should handle empty text."""
        result = get_text_stats("")

        assert result["char_count"] == 0
        assert result["word_count"] == 0
