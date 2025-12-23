# Contributing to Skills Extraction Pipeline

First off, thank you for considering contributing to this project! 🎉

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)
- [Code Style](#code-style)
- [Testing](#testing)

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code. Please be respectful and constructive in all interactions.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/skills-extraction-pipeline.git
   cd skills-extraction-pipeline
   ```
3. **Add the upstream remote**:
   ```bash
   git remote add upstream https://github.com/original-owner/skills-extraction-pipeline.git
   ```

## Development Setup

1. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install development dependencies**:
   ```bash
   make install-dev
   # Or: pip install -e ".[dev]"
   ```

3. **Install pre-commit hooks**:
   ```bash
   pre-commit install
   ```

4. **Verify your setup**:
   ```bash
   make test
   make lint
   ```

## Making Changes

1. **Create a new branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/your-bug-fix
   ```

2. **Make your changes** following our [code style](#code-style)

3. **Write or update tests** for your changes

4. **Run the test suite**:
   ```bash
   make test
   ```

5. **Run code quality checks**:
   ```bash
   make quality
   ```

## Commit Guidelines

We follow [Conventional Commits](https://www.conventionalcommits.org/) specification:

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: A new feature
- `fix`: A bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, semicolons, etc.)
- `refactor`: Code changes that neither fix bugs nor add features
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples

```bash
feat(extraction): add support for multi-word skills
fix(reader): handle empty CSV files gracefully
docs(readme): update installation instructions
test(normalizer): add edge case tests
```

## Pull Request Process

1. **Update documentation** if you're changing functionality

2. **Ensure all tests pass** and code quality checks succeed

3. **Update the CHANGELOG.md** with your changes

4. **Create a Pull Request** with:
   - A clear title following commit conventions
   - A description of what changes were made and why
   - Reference to any related issues

5. **Address review feedback** promptly

### PR Checklist

- [ ] Code follows the project's style guidelines
- [ ] Tests added/updated for the changes
- [ ] Documentation updated if needed
- [ ] CHANGELOG.md updated
- [ ] All tests passing
- [ ] No linting errors

## Code Style

### Python Style

- **Formatter**: [Black](https://black.readthedocs.io/) with 100 character line length
- **Linter**: [Ruff](https://github.com/astral-sh/ruff)
- **Type Checker**: [mypy](https://mypy.readthedocs.io/) in strict mode
- **Docstrings**: [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)

### Example Function

```python
def extract_skills(
    text: str,
    skill_set: set[str],
    min_length: int = 2,
) -> list[str]:
    """Extract skills from text using pattern matching.

    Args:
        text: The input text to search for skills.
        skill_set: Set of skills to look for (lowercase).
        min_length: Minimum skill length to consider.

    Returns:
        List of extracted skills, normalized and deduplicated.

    Raises:
        ValueError: If text is empty or skill_set is None.

    Example:
        >>> extract_skills("Python and SQL required", {"python", "sql"})
        ['Python', 'SQL']
    """
    if not text:
        raise ValueError("Text cannot be empty")
    ...
```

### Import Order

Imports should be organized in this order:
1. Standard library imports
2. Third-party imports
3. Local application imports

Each group separated by a blank line. Ruff will handle this automatically.

## Testing

### Running Tests

```bash
# All tests
make test

# Unit tests only
make test-unit

# Integration tests only
make test-integration

# Fast (no coverage)
make test-fast
```

### Writing Tests

- Place unit tests in `tests/unit/`
- Place integration tests in `tests/integration/`
- Use fixtures from `tests/conftest.py`
- Aim for >80% code coverage

### Test Example

```python
import pytest
from skills_extraction.extraction import extract_skills


class TestExtractSkills:
    """Tests for the extract_skills function."""

    def test_extract_single_skill(self, sample_skill_set):
        """Should extract a single skill from text."""
        result = extract_skills("Python developer needed", sample_skill_set)
        assert result == ["Python"]

    def test_extract_multiple_skills(self, sample_skill_set):
        """Should extract multiple skills from text."""
        result = extract_skills("Python and SQL experience", sample_skill_set)
        assert set(result) == {"Python", "SQL"}

    def test_empty_text_raises_error(self, sample_skill_set):
        """Should raise ValueError for empty text."""
        with pytest.raises(ValueError, match="cannot be empty"):
            extract_skills("", sample_skill_set)
```

---

Thank you for contributing! 🙏
