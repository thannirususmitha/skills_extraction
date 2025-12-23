# Installation

## Requirements

- Python 3.10+
- pip or conda

## Standard Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/skills-extraction-pipeline.git
cd skills-extraction-pipeline

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install package
pip install -e .
```

## Development Installation

For development with testing and linting tools:

```bash
pip install -e ".[dev]"
pre-commit install
```

## Full Installation

For all features including notebooks and documentation:

```bash
pip install -e ".[all]"
```

## Docker Installation

```bash
docker build -t skills-extraction:latest -f docker/Dockerfile .
docker run -v $(pwd)/data:/app/data skills-extraction:latest
```

## Verify Installation

```bash
python -c "from skills_extraction import __version__; print(__version__)"
```
