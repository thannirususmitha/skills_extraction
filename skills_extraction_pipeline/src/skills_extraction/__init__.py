"""
Skills Extraction Pipeline
==========================

Industry-grade skills extraction from job descriptions using NLP.

This package provides tools for:
- Extracting technical and soft skills from job descriptions
- Normalizing skill names using aliases
- Batch processing large datasets
- Generating analytics and reports

Quick Start:
    >>> from skills_extraction import ExtractionPipeline
    >>> pipeline = ExtractionPipeline.from_config("configs/config.yaml")
    >>> results = pipeline.run("data/01_raw/jobs.csv")

For CLI usage:
    $ skills-extract run --config configs/config.yaml
"""

__version__ = "2.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from skills_extraction.pipeline.pipeline import ExtractionPipeline
from skills_extraction.pipeline.runner import PipelineRunner
from skills_extraction.extraction.extractor import SkillExtractor
from skills_extraction.extraction.dictionary import SkillsDictionary

__all__ = [
    "__version__",
    "ExtractionPipeline",
    "PipelineRunner",
    "SkillExtractor",
    "SkillsDictionary",
]
