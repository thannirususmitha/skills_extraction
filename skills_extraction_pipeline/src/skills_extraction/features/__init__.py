"""
Features Module
===============

Text preprocessing and feature engineering.

Components:
    - text_cleaner: Text cleaning and normalization
"""

from skills_extraction.features.text_cleaner import clean_text, clean_column

__all__ = [
    "clean_text",
    "clean_column",
]
