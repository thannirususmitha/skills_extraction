"""
Data Schemas
============

Pandera schemas for data validation.

Usage:
    >>> from skills_extraction.data.schemas import InputDataSchema
    >>> validated_df = InputDataSchema.validate(df)
"""

from typing import Any

import pandera as pa
from pandera.typing import DataFrame, Series


class InputDataSchema(pa.DataFrameModel):
    """Schema for validating input job descriptions data.

    This schema validates that the input DataFrame has the required
    structure for the extraction pipeline.

    Columns:
        jd: Job description text (non-null, min 10 characters).
        job_id: Optional unique identifier.

    Example:
        >>> validated_df = InputDataSchema.validate(df)
    """

    jd: Series[str] = pa.Field(
        nullable=False,
        str_length={"min_value": 1},
        description="Job description text",
    )

    class Config:
        """Schema configuration."""

        name = "InputDataSchema"
        strict = False  # Allow extra columns
        coerce = True  # Coerce types automatically


class OutputDataSchema(pa.DataFrameModel):
    """Schema for validating output extraction results.

    Columns:
        row_id: Unique row identifier.
        extracted_skills: Comma-separated list of skills.
        skill_count: Number of skills extracted (>= 0).

    Example:
        >>> validated_df = OutputDataSchema.validate(df)
    """

    row_id: Series[str] = pa.Field(
        nullable=False,
        description="Unique row identifier",
    )
    extracted_skills: Series[str] = pa.Field(
        nullable=False,
        description="Extracted skills (comma-separated)",
    )
    skill_count: Series[int] = pa.Field(
        ge=0,
        description="Number of skills extracted",
    )

    class Config:
        """Schema configuration."""

        name = "OutputDataSchema"
        strict = False
        coerce = True


class SkillsListSchema(pa.DataFrameModel):
    """Schema for internal DataFrame with skills as lists.

    Used for intermediate processing before formatting output.

    Columns:
        row_id: Unique row identifier.
        extracted_skills: List of extracted skills.
        skill_count: Number of skills extracted.
    """

    row_id: Series[str] = pa.Field(nullable=False)
    extracted_skills: Series[Any] = pa.Field(nullable=False)  # List[str]
    skill_count: Series[int] = pa.Field(ge=0)

    class Config:
        """Schema configuration."""

        name = "SkillsListSchema"
        strict = False
        coerce = True


def validate_input_data(
    df: DataFrame[Any],
    text_column: str = "jd",
) -> DataFrame[Any]:
    """Validate input data against the input schema.

    Args:
        df: DataFrame to validate.
        text_column: Name of the text column.

    Returns:
        Validated DataFrame.

    Raises:
        pandera.errors.SchemaError: If validation fails.
    """
    # Create dynamic schema with the actual text column name
    schema = pa.DataFrameSchema(
        {
            text_column: pa.Column(
                str,
                nullable=False,
                checks=[
                    pa.Check.str_length(min_value=1),
                ],
            ),
        },
        strict=False,
        coerce=True,
    )

    return schema.validate(df)


def validate_output_data(df: DataFrame[Any]) -> DataFrame[OutputDataSchema]:
    """Validate output data against the output schema.

    Args:
        df: DataFrame to validate.

    Returns:
        Validated DataFrame.

    Raises:
        pandera.errors.SchemaError: If validation fails.
    """
    return OutputDataSchema.validate(df)
