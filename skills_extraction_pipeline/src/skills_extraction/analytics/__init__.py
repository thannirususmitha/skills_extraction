"""
Analytics Module
================

Statistics and reporting for extraction results.

Components:
    - statistics: Extraction statistics
    - reports: Report generation
"""

from skills_extraction.analytics.statistics import (
    get_skills_summary,
    get_skill_frequencies,
    get_skills_by_category,
)

__all__ = [
    "get_skills_summary",
    "get_skill_frequencies",
    "get_skills_by_category",
]
