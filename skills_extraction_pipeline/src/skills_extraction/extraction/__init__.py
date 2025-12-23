"""
Extraction Module
=================

Core skill extraction logic including matching, normalization, and deduplication.

Components:
    - dictionary: Skills dictionary loader
    - extractor: Main extraction engine
    - normalizer: Skill name normalization
    - matcher: Pattern matching utilities
"""

from skills_extraction.extraction.dictionary import SkillsDictionary, load_skills_dictionary
from skills_extraction.extraction.extractor import SkillExtractor, extract_skills
from skills_extraction.extraction.normalizer import normalize_skill, deduplicate_skills

__all__ = [
    "SkillsDictionary",
    "load_skills_dictionary",
    "SkillExtractor",
    "extract_skills",
    "normalize_skill",
    "deduplicate_skills",
]
