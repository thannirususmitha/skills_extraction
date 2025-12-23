"""
Skill Normalizer
================

Normalizes extracted skills to their canonical names using aliases.

Usage:
    >>> from skills_extraction.extraction import normalize_skill
    >>> normalize_skill("js", {"js": "JavaScript"})
    'JavaScript'
"""


def normalize_skill(
    skill: str,
    aliases: dict[str, str],
    default_case: str = "title",
) -> str:
    """Normalize a skill name to its canonical form.

    Args:
        skill: Raw skill string to normalize.
        aliases: Dictionary mapping aliases to canonical names.
        default_case: Case to apply if no alias found.
                     Options: "title", "upper", "lower", "preserve"

    Returns:
        Normalized skill name.

    Example:
        >>> normalize_skill("js", {"js": "JavaScript"})
        'JavaScript'
        >>> normalize_skill("python", {})
        'Python'
    """
    if not skill:
        return ""

    skill_lower = skill.lower().strip()

    # Check if it's an alias
    if skill_lower in aliases:
        return aliases[skill_lower]

    # Apply default case formatting
    if default_case == "title":
        return format_skill_title(skill)
    elif default_case == "upper":
        return skill.upper()
    elif default_case == "lower":
        return skill.lower()
    return skill  # preserve


def format_skill_title(skill: str) -> str:
    """Format skill name with proper title case.

    Handles special cases like acronyms and compound words.

    Args:
        skill: Skill name to format.

    Returns:
        Properly formatted skill name.
    """
    skill = skill.strip()

    # Acronyms that should stay uppercase
    uppercase_skills = {
        "sql", "html", "css", "api", "rest", "aws", "gcp",
        "ci/cd", "ui", "ux", "etl", "elt", "sas", "sap",
        "crm", "erp", "bi", "ai", "ml", "nlp", "cv",
        "tcp/ip", "dns", "http", "https", "ssh", "ssl", "tls",
        "json", "xml", "yaml", "csv", "jwt", "oauth", "saml",
        "ide", "sdk", "cli", "gui", "orm", "mvc", "mvvm",
        "nosql", "rdbms", "olap", "oltp", "sso", "ldap", "ad",
        "vba", "php", "ios",
    }

    if skill.lower() in uppercase_skills:
        return skill.upper()

    # Handle compound words with hyphens
    if "-" in skill:
        parts = skill.split("-")
        return "-".join(format_skill_title(part) for part in parts)

    # Handle skills with dots (like .NET, Node.js)
    if "." in skill and not skill.startswith("."):
        parts = skill.split(".")
        return ".".join(format_skill_title(part) if part else "" for part in parts)

    # Handle .NET specifically
    if skill.lower().startswith(".net"):
        return ".NET" + skill[4:]

    # Handle camelCase and PascalCase (like JavaScript, TypeScript)
    if any(c.isupper() for c in skill[1:]):
        return skill

    return skill.title()


def normalize_skills_list(
    skills: list[str],
    aliases: dict[str, str],
    remove_duplicates: bool = True,
) -> list[str]:
    """Normalize a list of skills.

    Args:
        skills: List of raw skill strings.
        aliases: Dictionary mapping aliases to canonical names.
        remove_duplicates: Remove duplicates after normalization.

    Returns:
        List of normalized skill names.
    """
    normalized: list[str] = []
    seen: set[str] = set()

    for skill in skills:
        norm_skill = normalize_skill(skill, aliases)

        if remove_duplicates:
            skill_lower = norm_skill.lower()
            if skill_lower not in seen:
                seen.add(skill_lower)
                normalized.append(norm_skill)
        else:
            normalized.append(norm_skill)

    return normalized


def deduplicate_skills(
    skills: list[str],
    case_sensitive: bool = False,
) -> list[str]:
    """Remove duplicate skills from a list.

    Preserves the first occurrence of each skill.

    Args:
        skills: List of skill strings.
        case_sensitive: Whether to consider case in deduplication.

    Returns:
        List with duplicates removed.

    Example:
        >>> deduplicate_skills(["Python", "python", "PYTHON"])
        ['Python']
    """
    if case_sensitive:
        return list(dict.fromkeys(skills))

    seen: set[str] = set()
    result: list[str] = []

    for skill in skills:
        skill_key = skill.lower()
        if skill_key not in seen:
            seen.add(skill_key)
            result.append(skill)

    return result


def get_skill_variations(
    canonical_skill: str,
    aliases: dict[str, str],
) -> list[str]:
    """Get all known variations/aliases for a canonical skill.

    Args:
        canonical_skill: The canonical skill name.
        aliases: Dictionary mapping aliases to canonical names.

    Returns:
        List of all aliases for this skill.
    """
    variations = [canonical_skill]

    for alias, canonical in aliases.items():
        if canonical.lower() == canonical_skill.lower():
            variations.append(alias)

    return variations
