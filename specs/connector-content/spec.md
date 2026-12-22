# CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.security.legal-peripherals-mcp — legal-peripherals-mcp

Owner: legal-peripherals-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `legal-peripherals-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Overlap check

Considered: the other connectors that hold company, contract or compliance records of their own system. None of them serves state registrations or the federal form for an employer number, so this connector does.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## Cross-connector use cases

### CQ-1 — Which customers with an open invoice are no longer registered?

Classes: `BusinessEntity` here, `SalesInvoice` from `erpnext-agent`.

- Join keys: the registered `name` of the entity and the customer name on the invoice.
- OWL: `BusinessEntity` is declared a subclass of the core `LegalEntity` class; the invoice names its customer.
- SHACL: an entity has one name and at most one `registryStatus`.
- UQL: match invoices whose customer has the name of an entity with a dissolved or inactive `registryStatus` and return the invoices with the entities.

### CQ-2 — Which privacy risks belong to a supplier, and where is that supplier registered?

Classes: `BusinessEntity` and `Jurisdiction` here, `Risk` from `onetrust-api`.

- Join keys: the registered `name` of the entity and the risk's `serviceRef` field, when it names the supplier.
- OWL: `incorporatedIn` links the entity to its `Jurisdiction`.
- SHACL: an entity is registered in at most one jurisdiction.
- UQL: match risks whose reference has the name of an entity and return the risks with the entity and its jurisdiction.

### CQ-3 — Which obligations have a control that a risk assessment covers?

Classes: `Obligation` here, `RiskAssessment` and `Control` from `ciso-assistant-api`.

- Join keys: the name of the control that this package attaches to the obligation and the name of the control under assessment.
- OWL: both packages describe the control as a `Control`.
- SHACL: an obligation names each control at most once.
- UQL: match obligations whose control has the name of an assessed control and return the obligations with the assessments.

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

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: Every packaged ontology class reaches a core class. Rows: `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R002`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
