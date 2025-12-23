"""
Data Module
===========

Handles data I/O operations including reading, writing, and validation.

Components:
    - readers: File readers for CSV and Excel
    - writers: Output writers for CSV and JSON
    - validators: Data validation with Pandera
    - schemas: Data schemas for input/output
"""

from skills_extraction.data.readers import read_file, read_csv, read_excel
from skills_extraction.data.writers import write_results, write_csv, write_json
from skills_extraction.data.schemas import InputDataSchema, OutputDataSchema

__all__ = [
    "read_file",
    "read_csv",
    "read_excel",
    "write_results",
    "write_csv",
    "write_json",
    "InputDataSchema",
    "OutputDataSchema",
]
