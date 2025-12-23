"""
Skills Dictionary
=================

Loads and manages skill dictionaries for extraction.

Usage:
    >>> from skills_extraction.extraction import SkillsDictionary
    >>> dictionary = SkillsDictionary.from_yaml("configs/skills_dictionary.yaml")
    >>> print(len(dictionary.skills))
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from skills_extraction.utils.exceptions import ConfigurationError
from skills_extraction.utils.logger import get_logger

logger = get_logger(__name__)

# Default dictionary path (relative to package)
DEFAULT_DICTIONARY_PATH = Path(__file__).parent.parent.parent.parent / "configs" / "skills_dictionary.yaml"


@dataclass
class SkillsDictionary:
    """Container for skills and their aliases.

    Attributes:
        skills: Set of all skills (lowercase for matching).
        aliases: Dict mapping aliases to canonical names.
        categories: Dict of skills organized by category.

    Example:
        >>> dictionary = SkillsDictionary.from_yaml("configs/skills_dictionary.yaml")
        >>> "python" in dictionary.skills
        True
        >>> dictionary.aliases.get("js")
        'JavaScript'
    """

    skills: set[str] = field(default_factory=set)
    aliases: dict[str, str] = field(default_factory=dict)
    categories: dict[str, list[str]] = field(default_factory=dict)

    @classmethod
    def from_yaml(cls, path: str | Path | None = None) -> "SkillsDictionary":
        """Load skills dictionary from a YAML file.

        Args:
            path: Path to YAML file. Uses default if None.

        Returns:
            SkillsDictionary instance.

        Raises:
            ConfigurationError: If file not found or invalid.
        """
        if path is None:
            path = DEFAULT_DICTIONARY_PATH

        path = Path(path)

        if not path.exists():
            raise ConfigurationError(f"Skills dictionary not found: {path}")

        try:
            with open(path, encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise ConfigurationError(f"Invalid YAML in skills dictionary: {e}") from e

        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SkillsDictionary":
        """Create dictionary from a parsed YAML dict.

        Args:
            data: Parsed YAML dictionary.

        Returns:
            SkillsDictionary instance.
        """
        skills: set[str] = set()
        categories: dict[str, list[str]] = {}
        aliases: dict[str, str] = {}

        # Process technical skills (nested structure)
        if "technical_skills" in data:
            for category, skill_list in data["technical_skills"].items():
                if isinstance(skill_list, list):
                    categories[category] = skill_list
                    for skill in skill_list:
                        skills.add(skill.lower())

        # Process soft skills (flat list)
        if "soft_skills" in data:
            categories["soft_skills"] = data["soft_skills"]
            for skill in data["soft_skills"]:
                skills.add(skill.lower())

        # Process aliases
        if "aliases" in data:
            for alias, canonical in data["aliases"].items():
                aliases[alias.lower()] = canonical

        logger.info(
            "Skills dictionary loaded",
            skills=len(skills),
            aliases=len(aliases),
            categories=len(categories),
        )

        return cls(skills=skills, aliases=aliases, categories=categories)

    def add_custom_skills(self, custom_path: str | Path) -> None:
        """Add skills from a custom dictionary file.

        Args:
            custom_path: Path to custom skills file (.yaml or .txt).
        """
        custom_path = Path(custom_path)

        if not custom_path.exists():
            raise ConfigurationError(f"Custom dictionary not found: {custom_path}")

        if custom_path.suffix in [".yaml", ".yml"]:
            with open(custom_path, encoding="utf-8") as f:
                data = yaml.safe_load(f)

            # Handle various structures
            if "skills" in data:
                for skill in data["skills"]:
                    self.skills.add(skill.lower())

            if "technical_skills" in data:
                for category, skill_list in data["technical_skills"].items():
                    if isinstance(skill_list, list):
                        for skill in skill_list:
                            self.skills.add(skill.lower())

            if "soft_skills" in data:
                for skill in data["soft_skills"]:
                    self.skills.add(skill.lower())

            if "aliases" in data:
                for alias, canonical in data["aliases"].items():
                    self.aliases[alias.lower()] = canonical

        elif custom_path.suffix == ".txt":
            with open(custom_path, encoding="utf-8") as f:
                for line in f:
                    skill = line.strip()
                    if skill and not skill.startswith("#"):
                        self.skills.add(skill.lower())

        else:
            raise ConfigurationError(
                f"Unsupported custom dictionary format: {custom_path.suffix}"
            )

        logger.info(
            "Custom skills added",
            file=str(custom_path),
            total_skills=len(self.skills),
        )

    def get_canonical_name(self, skill: str) -> str:
        """Get the canonical name for a skill.

        Args:
            skill: Skill name (may be an alias).

        Returns:
            Canonical skill name.
        """
        skill_lower = skill.lower()
        return self.aliases.get(skill_lower, skill)

    def contains(self, skill: str) -> bool:
        """Check if a skill exists in the dictionary.

        Args:
            skill: Skill name to check.

        Returns:
            True if skill exists.
        """
        return skill.lower() in self.skills or skill.lower() in self.aliases

    def get_skills_by_category(self, category: str) -> list[str]:
        """Get all skills in a category.

        Args:
            category: Category name.

        Returns:
            List of skills in the category.
        """
        return self.categories.get(category, [])

    def __len__(self) -> int:
        """Return total number of skills."""
        return len(self.skills)


def load_skills_dictionary(
    dictionary_path: str | Path | None = None,
    custom_path: str | Path | None = None,
) -> tuple[set[str], dict[str, str]]:
    """Load skills dictionary and aliases.

    Convenience function for loading skills.

    Args:
        dictionary_path: Path to main dictionary.
        custom_path: Path to custom skills file (optional).

    Returns:
        Tuple of (skills set, aliases dict).

    Example:
        >>> skills, aliases = load_skills_dictionary()
        >>> "python" in skills
        True
    """
    dictionary = SkillsDictionary.from_yaml(dictionary_path)

    if custom_path:
        dictionary.add_custom_skills(custom_path)

    return dictionary.skills, dictionary.aliases
