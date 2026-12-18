"""Read-only lookup tools (CONN-LEGAL-PERIPHERALS-MCP-R001)."""

import asyncio

import pytest
from fastmcp import Client

from legal_peripherals_mcp.mcp_server import get_mcp_instance

pytestmark = pytest.mark.spec("CONN-LEGAL-PERIPHERALS-MCP-R001")

READ_ONLY_TOOLS = {
    "legal_list_statute_coverage",
    "legal_lookup_statute_rules",
    "legal_sos_entity_lookup",
    "legal_list_compliance_domains",
    "legal_list_regulations",
    "legal_get_regulation",
    "legal_lookup_sector",
    "legal_lookup_data_class",
    "legal_gate_requirements",
}


def _tools(monkeypatch):
    monkeypatch.setattr("sys.argv", ["legal-peripherals-mcp"])
    mcp, *_ = get_mcp_instance()
    return mcp, {tool.name: tool for tool in asyncio.run(mcp.list_tools())}


def test_lookups_are_listed_read_only(monkeypatch):
    _, tools = _tools(monkeypatch)
    for name in READ_ONLY_TOOLS:
        assert tools[name].annotations.read_only_hint is True, name
        assert tools[name].annotations.destructive_hint is False, name
    assert (
        tools["legal_draft_ein_form"].annotations is None
        or not tools["legal_draft_ein_form"].annotations.read_only_hint
    )


def test_statute_coverage_takes_no_arguments_and_lists_sources(monkeypatch):
    mcp, tools = _tools(monkeypatch)
    assert not (tools["legal_list_statute_coverage"].parameters or {}).get("required")

    async def _call():
        async with Client(mcp) as client:
            return await client.call_tool("legal_list_statute_coverage", {})

    coverage = asyncio.run(_call()).structured_content
    assert {"state": "DE", "entity_type": "LLC"} in coverage["specific_rules"]
    assert "voting" in coverage["topics"] and "template" not in coverage["topics"]
    assert "TX" in coverage["states"]


#: The tools that had no `legal_` prefix, and the served tool that replaces each.
RETIRED_TOOLS = {
    "draft_ein_form": "legal_draft_ein_form",
    "sos_entity_lookup": "legal_sos_entity_lookup",
    "lookup_statute_rules": "legal_lookup_statute_rules",
}


def test_retired_tool_names_point_to_their_successors(monkeypatch):
    """Each retired name is declared retired, no longer served, and its successor is served."""
    from pathlib import Path

    from scion_sdk.connector_builder.check_tool_parity import (
        declared_retired_tools,
        lost_tools,
    )

    _, tools = _tools(monkeypatch)
    served = set(tools)
    repo = Path(__file__).resolve().parents[1]
    retired = declared_retired_tools(repo)
    assert set(RETIRED_TOOLS) <= retired
    assert not set(RETIRED_TOOLS) & served
    assert set(RETIRED_TOOLS.values()) <= served
    assert all(new == f"legal_{old}" for old, new in RETIRED_TOOLS.items())
    # The previous release served the old names: none is a lost tool.
    assert lost_tools(set(RETIRED_TOOLS), served, retired) == []
    # Without the declaration the same check names all three as lost.
    assert lost_tools(set(RETIRED_TOOLS), served, set()) == sorted(RETIRED_TOOLS)
