"""
Pipeline Module
===============

Pipeline orchestration for skills extraction.

Components:
    - pipeline: Main pipeline class
    - runner: Pipeline execution
"""

from skills_extraction.pipeline.pipeline import ExtractionPipeline
from skills_extraction.pipeline.runner import PipelineRunner, PipelineResult

__all__ = [
    "ExtractionPipeline",
    "PipelineRunner",
    "PipelineResult",
]
