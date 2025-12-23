"""
Extraction Pipeline
===================

Main pipeline class for skills extraction.

Usage:
    >>> from skills_extraction import ExtractionPipeline
    >>> pipeline = ExtractionPipeline.from_config("configs/config.yaml")
    >>> results = pipeline.run("data/01_raw/jobs.csv")
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from skills_extraction.config.loader import PipelineConfig, load_config
from skills_extraction.data.readers import (
    read_file,
    validate_columns,
    handle_missing_data,
    add_row_ids,
)
from skills_extraction.data.writers import write_results, write_summary_report
from skills_extraction.extraction.dictionary import SkillsDictionary
from skills_extraction.extraction.extractor import SkillExtractor
from skills_extraction.features.text_cleaner import clean_column
from skills_extraction.pipeline.runner import PipelineResult
from skills_extraction.utils.logger import get_logger, PipelineLogger

logger = get_logger(__name__)


@dataclass
class ExtractionPipeline:
    """Main pipeline for extracting skills from job descriptions.

    Orchestrates the complete extraction workflow:
    1. Load configuration
    2. Read input data
    3. Validate and preprocess
    4. Extract skills
    5. Write results

    Attributes:
        config: Pipeline configuration.
        dictionary: Skills dictionary.
        extractor: Skill extractor instance.

    Example:
        >>> pipeline = ExtractionPipeline.from_config("configs/config.yaml")
        >>> results = pipeline.run()
        >>> print(results.total_skills)
    """

    config: PipelineConfig
    dictionary: SkillsDictionary
    extractor: SkillExtractor

    @classmethod
    def from_config(cls, config_path: str | Path) -> "ExtractionPipeline":
        """Create pipeline from configuration file.

        Args:
            config_path: Path to configuration YAML file.

        Returns:
            Configured ExtractionPipeline instance.
        """
        config = load_config(config_path)

        # Load skills dictionary
        dictionary = SkillsDictionary.from_yaml(config.extraction.skills_dictionary)

        if config.extraction.custom_skills_file:
            dictionary.add_custom_skills(config.extraction.custom_skills_file)

        # Create extractor
        extractor = SkillExtractor(
            skill_set=dictionary.skills,
            aliases=dictionary.aliases,
            min_length=config.extraction.min_skill_length,
            case_sensitive=config.extraction.case_sensitive,
        )

        return cls(config=config, dictionary=dictionary, extractor=extractor)

    def run(
        self,
        input_path: str | Path | None = None,
        preview: bool = False,
        limit: int | None = None,
    ) -> PipelineResult:
        """Execute the extraction pipeline.

        Args:
            input_path: Override input file path.
            preview: If True, don't write output files.
            limit: Limit number of records to process.

        Returns:
            PipelineResult with extraction statistics.
        """
        import time

        start_time = time.time()

        # Use provided path or config path
        file_path = Path(input_path) if input_path else self.config.input.file_path

        result = PipelineResult(
            success=False,
            records_processed=0,
            total_skills=0,
            unique_skills=0,
            output_file=None,
            errors=[],
        )

        try:
            # Step 1: Read input file
            with PipelineLogger("Reading input file"):
                df = read_file(
                    file_path,
                    encoding=self.config.input.encoding,
                )
                logger.info(f"Loaded {len(df)} records")

                # Apply limit
                processing_limit = limit or self.config.processing.limit
                if processing_limit:
                    df = df.head(processing_limit)
                    logger.info(f"Limited to {len(df)} records")

            # Step 2: Validate columns
            with PipelineLogger("Validating columns"):
                text_column, id_column = validate_columns(
                    df,
                    self.config.input.text_column,
                    self.config.input.id_column,
                )

            # Step 3: Handle missing data
            with PipelineLogger("Handling missing data"):
                df, empty_count = handle_missing_data(
                    df,
                    text_column,
                    skip_empty=self.config.processing.skip_empty,
                )
                if empty_count > 0:
                    result.errors.append(f"Skipped {empty_count} empty records")

            # Step 4: Add row IDs
            with PipelineLogger("Adding row IDs"):
                df = add_row_ids(df, id_column)

            # Step 5: Preprocess text
            with PipelineLogger("Preprocessing text"):
                df = clean_column(df, text_column, output_column="cleaned_text")

            # Step 6: Extract skills
            with PipelineLogger("Extracting skills"):
                df = self.extractor.extract_batch(
                    df,
                    text_column="cleaned_text",
                    show_progress=self.config.processing.show_progress,
                )

            # Step 7: Calculate statistics
            result.records_processed = len(df)
            result.total_skills = int(df["skill_count"].sum())
            result.unique_skills = len(
                set(
                    skill
                    for skills in df["extracted_skills"]
                    if isinstance(skills, list)
                    for skill in skills
                )
            )

            # Step 8: Write output
            if not preview:
                with PipelineLogger("Writing output"):
                    output_path = write_results(
                        df,
                        output_path=self.config.output.file_path,
                        format=self.config.output.format,
                        skills_format=self.config.output.skills_format,
                        include_skill_count=self.config.output.include_skill_count,
                    )
                    result.output_file = output_path

                # Generate summary report if configured
                if self.config.reporting.generate_summary:
                    summary_path = Path(output_path).with_suffix(".summary.txt")
                    write_summary_report(
                        df,
                        summary_path,
                        top_n_skills=self.config.reporting.top_n_skills,
                    )
            else:
                logger.info("Preview mode - skipping output write")

            result.success = True
            result.elapsed_seconds = time.time() - start_time

            logger.info(
                "Pipeline completed successfully",
                records=result.records_processed,
                skills=result.total_skills,
                unique=result.unique_skills,
                elapsed=f"{result.elapsed_seconds:.2f}s",
            )

        except Exception as e:
            result.errors.append(str(e))
            result.elapsed_seconds = time.time() - start_time
            logger.error(f"Pipeline failed: {e}")
            raise

        return result

    def extract_from_text(self, text: str) -> list[str]:
        """Extract skills from a single text string.

        Convenience method for one-off extractions.

        Args:
            text: Job description text.

        Returns:
            List of extracted skills.
        """
        from skills_extraction.features.text_cleaner import clean_text

        cleaned = clean_text(text)
        return self.extractor.extract(cleaned)

    def extract_from_dataframe(
        self,
        df: pd.DataFrame,
        text_column: str,
    ) -> pd.DataFrame:
        """Extract skills from a DataFrame.

        Args:
            df: DataFrame with job descriptions.
            text_column: Name of column containing text.

        Returns:
            DataFrame with extracted skills.
        """
        df = df.copy()
        df = clean_column(df, text_column, output_column="cleaned_text")
        return self.extractor.extract_batch(df, text_column="cleaned_text")
