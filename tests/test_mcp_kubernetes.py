import pytest
from fastmcp import Client
from fastmcp.skills.client import SkillsClientExtension

from src.server import kubernetes


def skills_client():
    return Client(kubernetes, extensions=[SkillsClientExtension()])


@pytest.mark.anyio
async def test_kubernetes_serves_its_skills():
    async with skills_client() as client:
        skills = await client.list_skills()
    names = {skill.frontmatter.name for skill in skills}
    assert "kubernetes-yaml" in names


@pytest.mark.anyio
async def test_supporting_files_are_served():
    async with skills_client() as client:
        skill = await client.read_skill("skill://buc/kubernetes-yaml/SKILL.md")
    assert skill.files["resources/deployment-ref.yaml"]


@pytest.mark.anyio
async def test_kubernetes_exposes_a_tool():
    async with Client(kubernetes) as client:
        tools = await client.list_tools()
    assert tools
