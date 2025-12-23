"""
Pytest Configuration and Fixtures
==================================

Shared fixtures for the test suite.
"""

from pathlib import Path
from typing import Generator

import pandas as pd
import pytest


@pytest.fixture
def sample_skill_set() -> set[str]:
    """Sample set of skills for testing."""
    return {
        "python",
        "javascript",
        "sql",
        "react",
        "node.js",
        "aws",
        "docker",
        "kubernetes",
        "machine learning",
        "data analysis",
        "communication",
        "leadership",
        "c++",
        "c#",
        ".net",
    }


@pytest.fixture
def sample_aliases() -> dict[str, str]:
    """Sample aliases for testing."""
    return {
        "js": "JavaScript",
        "ts": "TypeScript",
        "py": "Python",
        "ml": "Machine Learning",
        "k8s": "Kubernetes",
        "tf": "TensorFlow",
        "np": "NumPy",
        "pd": "pandas",
    }


@pytest.fixture
def sample_job_descriptions() -> list[str]:
    """Sample job descriptions for testing."""
    return [
        "Looking for a Python developer with experience in SQL and AWS.",
        "Senior JavaScript engineer needed. Must know React and Node.js.",
        "Data scientist role requiring Python, Machine Learning, and SQL skills.",
        "Full stack developer with C# and .NET Core experience.",
        "DevOps engineer with Docker, Kubernetes (k8s), and AWS knowledge.",
        "",  # Empty description
        "   ",  # Whitespace only
        "No skills mentioned here.",
    ]


@pytest.fixture
def sample_dataframe(sample_job_descriptions: list[str]) -> pd.DataFrame:
    """Sample DataFrame with job descriptions."""
    return pd.DataFrame({
        "job_id": [f"job_{i}" for i in range(len(sample_job_descriptions))],
        "jd": sample_job_descriptions,
        "company": ["Company A", "Company B", "Company C", "Company D",
                    "Company E", "Company F", "Company G", "Company H"],
    })


@pytest.fixture
def sample_extracted_df() -> pd.DataFrame:
    """Sample DataFrame with extracted skills."""
    return pd.DataFrame({
        "row_id": ["row_0", "row_1", "row_2", "row_3", "row_4"],
        "extracted_skills": [
            ["Python", "SQL", "AWS"],
            ["JavaScript", "React", "Node.js"],
            ["Python", "Machine Learning", "SQL"],
            ["C#", ".NET"],
            ["Docker", "Kubernetes", "AWS"],
        ],
        "skill_count": [3, 3, 3, 2, 3],
    })


@pytest.fixture
def temp_dir(tmp_path: Path) -> Path:
    """Temporary directory for test files."""
    return tmp_path


@pytest.fixture
def sample_config_dict() -> dict:
    """Sample configuration dictionary."""
    return {
        "input": {
            "file_path": "data/01_raw/test.csv",
            "text_column": "jd",
            "id_column": "job_id",
            "encoding": "utf-8",
        },
        "output": {
            "file_path": "data/03_processed/output.csv",
            "format": "csv",
            "include_skill_count": True,
            "skills_format": "comma",
        },
        "extraction": {
            "extract_technical": True,
            "extract_soft_skills": True,
            "skills_dictionary": "configs/skills_dictionary.yaml",
            "min_skill_length": 2,
            "case_sensitive": False,
        },
        "processing": {
            "limit": None,
            "batch_size": 1000,
            "skip_empty": True,
            "show_progress": False,
        },
        "logging": {
            "level": "INFO",
            "format": "console",
            "file": None,
        },
        "reporting": {
            "generate_summary": True,
            "top_n_skills": 20,
        },
    }


@pytest.fixture
def sample_csv_file(temp_dir: Path, sample_job_descriptions: list[str]) -> Path:
    """Create a sample CSV file for testing."""
    file_path = temp_dir / "test_jobs.csv"
    df = pd.DataFrame({
        "job_id": [f"job_{i}" for i in range(len(sample_job_descriptions))],
        "jd": sample_job_descriptions,
    })
    df.to_csv(file_path, index=False)
    return file_path


@pytest.fixture
def sample_config_file(temp_dir: Path, sample_config_dict: dict) -> Path:
    """Create a sample config file for testing."""
    import yaml

    file_path = temp_dir / "config.yaml"
    with open(file_path, "w") as f:
        yaml.dump(sample_config_dict, f)
    return file_path


@pytest.fixture(autouse=True)
def reset_logging() -> Generator[None, None, None]:
    """Reset logging configuration after each test."""
    import logging

    yield

    # Reset logging
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
