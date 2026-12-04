"""Repo rules FastMCP cannot enforce: the three-level layout and name uniqueness."""

from collections import defaultdict
from pathlib import Path

import frontmatter
import pytest

SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"
SKILL_FILES = sorted(SKILLS_DIR.rglob("SKILL.md"))


def test_skills_exist():
    assert SKILL_FILES


@pytest.mark.parametrize("skill_md", SKILL_FILES, ids=lambda p: str(p))
def test_skill_sits_at_category_source_skill(skill_md):
    relative = skill_md.relative_to(SKILLS_DIR)
    assert len(relative.parts) == 4, (
        f"{relative} must be at <category>/<source>/<skill>/SKILL.md"
    )


def test_skill_names_are_unique_across_the_repo():
    by_name = defaultdict(list)
    for skill_md in SKILL_FILES:
        name = frontmatter.load(skill_md).metadata.get("name")
        by_name[name].append(str(skill_md.relative_to(SKILLS_DIR)))
    duplicates = {name: paths for name, paths in by_name.items() if len(paths) > 1}
    assert not duplicates, f"skill names must be unique: {duplicates}"
