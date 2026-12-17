# CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares `legal-peripherals-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `legal_peripherals_mcp` from it.

## Technical Context

- **Language/Version**: Python 3.14 (floor 3.12)
- **Primary Dependencies**: scion-sdk, fastmcp
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest; the proof level each row names
- **Target Platform**: Linux containers
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A
- **Constraints**: one tool per API operation; shared capabilities come from the SDK
- **Scale/Scope**: 1 rows

## Constitution Check

- One owner per concept: pass. The connector owns one external system's calls, mappings and tools only.
- Connectors depend on the SDK and are called through arbora: pass.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
pyproject.toml  existing
tests/test_default_content_surfaces.py  existing
```

## Phase 0: Research

No unknowns. Each row names the code it touches.

## Phase 1: Design

The rows are delivered in place; the design is the caller chain below.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply: `ruff-format`, `connector-standard`, `secrets`, `tests-fast`. Each row names its proving test. No suppression and no duplicate implementation.

## Production caller chain

1. `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R001`: the `legal-peripherals-mcp` console script (pyproject.toml) loads the `scion_sdk.connector` entry point `legal_peripherals_mcp:connector` -> legal_peripherals_mcp/__init__.py::connector (a Connector with no content= argument) -> the SDK default content registration serves skill://, ontology:// and prompts.
2. `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R002`: the `legal-peripherals-mcp` console script (pyproject.toml) loads the `scion_sdk.connector` entry point `legal_peripherals_mcp:connector` -> legal_peripherals_mcp/__init__.py::connector -> the SDK default content registration serves the ontology modules, whose root classes extend core classes.
3. `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004`: MCP `prompts/list` -> `legal_peripherals_mcp/prompts/legal-peripherals-commercial-counsel.json` served by the SDK from the package.
4. `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005`: MCP `prompts/list` -> `legal_peripherals_mcp/prompts/legal-peripherals-compliance-counsel.json` served by the SDK from the package.
5. `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R006`: MCP `prompts/list` -> `legal_peripherals_mcp/prompts/legal-peripherals-employment-counsel.json` served by the SDK from the package.
6. `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R007`: MCP `prompts/list` -> `legal_peripherals_mcp/prompts/legal-peripherals-formation-specialist.json` served by the SDK from the package.
7. `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R008`: MCP `prompts/list` -> `legal_peripherals_mcp/prompts/legal-peripherals-operator.json` served by the SDK from the package.

## Cross-repo seams

none. The cited owner rows are library capabilities the connector calls in process; spec.md names them.
