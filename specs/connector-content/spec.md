# CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.security.legal-peripherals-mcp — legal-peripherals-mcp

Owner: legal-peripherals-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `legal-peripherals-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `legal-peripherals-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Test: `tests/test_default_content_surfaces.py::test_default_content_surfaces`.
2. **Given** the packaged ontology modules, **When** the behaviour of row `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R002` (ontology rolls up to core) is exercised, **Then** every class has a path to a core class. Test: `tests/test_ontology_core_rollup.py::test_every_class_rolls_up_to_core`.

### Edge Cases

- If `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R002` is not met, its proving test fails: a class without a path to a core class.

## Requirements

- **FR-001**: Default content. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R001`.
- **FR-002**: Ontology rolls up to core. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R002`.
- **FR-003**: Commercial counsel agent. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004`.
- **FR-004**: Compliance counsel agent. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005`.
- **FR-005**: Employment counsel agent. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R006`.
- **FR-006**: Formation specialist agent. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R007`.
- **FR-007**: Legal peripherals operator agent. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R008`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: Every packaged ontology class reaches a core class. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R002`.
- **SC-003**: The prompt `legal-peripherals-commercial-counsel` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004`.
- **SC-004**: The prompt `legal-peripherals-compliance-counsel` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005`.
- **SC-005**: The prompt `legal-peripherals-employment-counsel` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R006`.
- **SC-006**: The prompt `legal-peripherals-formation-specialist` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R007`.
- **SC-007**: The prompt `legal-peripherals-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R008`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R006` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-007 | [test-spec.md](test-spec.md) |
