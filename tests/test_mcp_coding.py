import pytest
from fastmcp import Client
from fastmcp.skills.client import SkillsClientExtension

from src.server import coding


def skills_client():
    return Client(coding, extensions=[SkillsClientExtension()])


@pytest.mark.anyio
async def test_coding_serves_its_skills():
    async with skills_client() as client:
        skills = await client.list_skills()
    names = {skill.frontmatter.name for skill in skills}
    assert {"grill-me", "tdd", "frontend-design", "swe-prd-next"} <= names


@pytest.mark.anyio
async def test_supporting_files_are_served():
    async with skills_client() as client:
        skill = await client.read_skill("skill://mattpocock/grill-me/SKILL.md")
    assert skill.files["resources/CONTEXT-FORMAT.md"]


@pytest.mark.anyio
async def test_coding_exposes_a_tool():
    async with Client(coding) as client:
        tools = await client.list_tools()
    assert tools
