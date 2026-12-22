"""No digit of a responsible party's number leaves the EIN tool."""

import asyncio
import logging
import secrets

import pytest
from fastmcp import Client
from scion_sdk.connector import build_server

from legal_peripherals_mcp import kg_ingest

ROW = "CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004"


def _number() -> str:
    """Nine random digits that start with 000, which is never issued."""
    return f"000-{secrets.randbelow(90) + 10}-{secrets.randbelow(9000) + 1000}"


def _call(arguments: dict) -> str:
    async def call() -> str:
        server = build_server("legal_peripherals_mcp", command_args=[])[1]
        async with Client(server) as client:
            answer = await client.call_tool(
                "draft_ein_form", arguments, raise_on_error=False
            )
            return str(answer.content)

    return asyncio.run(call())


# spec: CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004
@pytest.mark.spec(ROW)
@pytest.mark.parametrize("given", ["valid", "too long", "a number", "a list", "alone"])
def test_no_digit_of_the_number_leaves_the_tool(
    given, monkeypatch, caplog, capfd
) -> None:
    monkeypatch.setenv("LEGAL_KG_INGEST", "true")
    stored: list[dict] = []

    async def store(legal_name: str, **fields) -> None:
        stored.append({"legal_name": legal_name, **fields})

    monkeypatch.setattr(kg_ingest, "ingest_ein_application", store)
    number = _number()
    digits = number[-4:]
    sent = {
        "valid": number,
        "too long": f"{number}0",
        "a number": int(f"9{number.replace('-', '')}"),
        "a list": [number],
        "alone": number,
    }[given]
    arguments = {"responsible_party_ssn": sent}
    if given != "alone":
        arguments["legal_name"] = "Example LLC"
    with caplog.at_level(logging.DEBUG, logger="legal_peripherals_mcp"):
        answer = _call(arguments)
    printed = capfd.readouterr()
    assert digits not in answer
    assert digits not in str(stored)
    assert digits not in caplog.text
    assert digits not in printed.out + printed.err
    assert ("SSN: set" in answer) is (given == "valid")
    assert bool(stored) is (given == "valid")


# spec: CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004
@pytest.mark.spec(ROW)
def test_the_draft_says_when_no_number_is_set(monkeypatch) -> None:
    monkeypatch.setenv("LEGAL_KG_INGEST", "false")
    assert "SSN: not set" in _call({"legal_name": "Example LLC"})
