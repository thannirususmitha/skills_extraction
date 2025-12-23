# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial release of the refactored pipeline

## [2.0.0] - 2024-XX-XX

### Added
- Complete project restructure following Cookiecutter Data Science template
- Modern Python packaging with `pyproject.toml`
- Pydantic settings for type-safe configuration
- Pandera schemas for data validation
- Typer CLI with rich output
- Structured logging with structlog
- Comprehensive test suite with pytest
- Pre-commit hooks for code quality
- Docker support
- GitHub Actions CI/CD
- MkDocs documentation

### Changed
- Migrated from `setup.py` to `pyproject.toml`
- Refactored all modules with type hints
- Improved error handling with custom exceptions
- Enhanced logging with context-aware messages

### Removed
- Legacy `setup.py` packaging
- Old-style argparse CLI

## [1.0.0] - 2024-XX-XX

### Added
- Initial implementation of skills extraction pipeline
- Support for CSV and Excel input files
- Technical and soft skills extraction
- Skill normalization with aliases
- Basic configuration via YAML
- Summary report generation

---

[Unreleased]: https://github.com/yourusername/skills-extraction-pipeline/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/yourusername/skills-extraction-pipeline/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/yourusername/skills-extraction-pipeline/releases/tag/v1.0.0
