"""
Configuration Module
====================

Handles configuration loading, validation, and settings management.

Components:
    - Settings: Pydantic settings for environment variables
    - ConfigLoader: YAML configuration loader with validation
"""

from skills_extraction.config.settings import Settings, get_settings
from skills_extraction.config.loader import ConfigLoader, load_config

__all__ = [
    "Settings",
    "get_settings",
    "ConfigLoader",
    "load_config",
]
