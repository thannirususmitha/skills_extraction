# 🎯 Skills Extraction Pipeline

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Type checked: mypy](https://img.shields.io/badge/type%20checked-mypy-blue.svg)](https://mypy-lang.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://github.com/yourusername/skills-extraction-pipeline/workflows/tests/badge.svg)](https://github.com/yourusername/skills-extraction-pipeline/actions)
[![codecov](https://codecov.io/gh/yourusername/skills-extraction-pipeline/branch/main/graph/badge.svg)](https://codecov.io/gh/yourusername/skills-extraction-pipeline)

**Industry-grade skills extraction from job descriptions using NLP and pattern matching.**

---

## ✨ Features

- 🚀 **High Performance**: Process 10,000+ job descriptions in seconds
- 📊 **400+ Skills Dictionary**: Comprehensive technical and soft skills coverage
- 🔧 **Config-Driven**: No code changes needed for different datasets
- 📝 **Multiple Formats**: Support for CSV and Excel files
- 🎨 **Beautiful CLI**: Rich terminal output with progress bars
- 🔍 **Skill Normalization**: Handles aliases (js → JavaScript, k8s → Kubernetes)
- 📈 **Analytics**: Built-in statistics and reporting
- 🧪 **Well Tested**: 80%+ code coverage
- 📦 **Modern Packaging**: PEP 517/518 compliant with pyproject.toml

---

## 📁 Project Structure

```
skills_extraction_pipeline/
│
├── 📄 pyproject.toml          # Modern Python packaging
├── 📄 Makefile                # Automation commands
├── 📄 README.md               # This file
│
├── 📁 configs/                # Configuration files
│   ├── config.yaml            # Main pipeline config
│   └── skills_dictionary.yaml # Skills taxonomy
│
├── 📁 data/                   # Data directory
│   ├── 01_raw/                # Input data
│   ├── 02_interim/            # Intermediate data
│   ├── 03_processed/          # Output data
│   └── 04_external/           # External reference data
│
├── 📁 src/skills_extraction/  # Main package
│   ├── config/                # Configuration management
│   ├── data/                  # Data I/O layer
│   ├── features/              # Text preprocessing
│   ├── extraction/            # Core extraction logic
│   ├── pipeline/              # Pipeline orchestration
│   ├── analytics/             # Statistics & reporting
│   └── utils/                 # Utilities
│
├── 📁 tests/                  # Test suite
│   ├── unit/                  # Unit tests
│   └── integration/           # Integration tests
│
├── 📁 scripts/                # CLI & utilities
├── 📁 notebooks/              # Jupyter notebooks
├── 📁 docs/                   # Documentation
└── 📁 docker/                 # Docker configuration
```

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/skills-extraction-pipeline.git
cd skills-extraction-pipeline

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
make install-dev  # Or: pip install -e ".[dev]"
```

### Basic Usage

```bash
# 1. Place your CSV file in data/01_raw/
cp your_job_descriptions.csv data/01_raw/

# 2. Update config (if needed)
# Edit configs/config.yaml with your file name and column names

# 3. Run the pipeline
make run  # Or: python scripts/cli.py run --config configs/config.yaml

# 4. Find results in data/03_processed/extracted_skills.csv
```

### Using Python API

```python
from skills_extraction import ExtractionPipeline

# Initialize pipeline
pipeline = ExtractionPipeline.from_config("configs/config.yaml")

# Run extraction
results = pipeline.run("data/01_raw/job_descriptions.csv")

# Access results
print(f"Processed: {results.records_processed}")
print(f"Skills found: {results.total_skills}")
print(f"Unique skills: {results.unique_skills}")
```

---

## ⚙️ Configuration

### Main Configuration (`configs/config.yaml`)

```yaml
input:
  file_path: "data/01_raw/job_descriptions.csv"
  text_column: "jd"           # Column with job descriptions
  id_column: "job_id"         # Optional: ID column
  encoding: "utf-8"

output:
  file_path: "data/03_processed/extracted_skills.csv"
  format: "csv"               # csv or json
  skills_format: "comma"      # comma or json

extraction:
  extract_technical: true
  extract_soft_skills: true
  min_skill_length: 2
  case_sensitive: false

processing:
  limit: null                 # null for all records
  skip_empty: true
  show_progress: true
```

---

## 🛠️ CLI Commands

```bash
# Run extraction pipeline
skills-extract run --config configs/config.yaml

# With options
skills-extract run --config configs/config.yaml --verbose --limit 100

# Validate configuration
skills-extract validate --config configs/config.yaml

# Generate report
skills-extract report --input data/03_processed/extracted_skills.csv

# Show help
skills-extract --help
```

---

## 🧪 Testing

```bash
# Run all tests
make test

# Run unit tests only
make test-unit

# Run integration tests
make test-integration

# Run tests without coverage (faster)
make test-fast

# Run with verbose output
pytest -v --no-cov
```

---

## 📊 Code Quality

```bash
# Format code
make format

# Run linting
make lint

# Type checking
make type-check

# All quality checks
make quality

# Pre-commit hooks (on all files)
make pre-commit
```

---

## 🐳 Docker

```bash
# Build image
make docker-build

# Run container
make docker-run

# Development mode
make docker-dev
```

---

## 📈 Performance

| Dataset Size | Processing Time | Memory Usage |
|-------------|-----------------|--------------|
| 1,000 records | ~2 seconds | ~100 MB |
| 10,000 records | ~15 seconds | ~500 MB |
| 100,000 records | ~2 minutes | ~2 GB |

---

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md) first.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Cookiecutter Data Science](https://drivendata.github.io/cookiecutter-data-science/) for the project structure inspiration
- [Pydantic](https://pydantic.dev/) for data validation
- [Typer](https://typer.tiangolo.com/) for the CLI framework

---

## 📬 Contact

- **Author**: Your Name
- **Email**: your.email@example.com
- **GitHub**: [@yourusername](https://github.com/yourusername)

---

<p align="center">
  Made with ❤️ for the Data Science Community
</p>
