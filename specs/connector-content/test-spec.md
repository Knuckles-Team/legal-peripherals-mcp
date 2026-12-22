# CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py` | The listings include the packaged skills, ontology and prompts. |
| T-002 | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R002` | `tests/test_ontology_core_rollup.py`, `tests/test_ontology_one_schema.py` | Every class of every module has a path to a core class, and no core-owned term or old IRI base is declared. |

## Row test entries

- `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R003`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004`: `tests/test_party_number.py::test_no_digit_of_the_number_leaves_the_tool` — sends a random number in the valid form, too long, as a number, in a list and without the name of the entity, and asserts that its digits are in no answer, stored record, log or console output; `tests/test_party_number.py::test_the_draft_says_when_no_number_is_set` asserts `not set`.
- `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005`: `tests/test_mcp_ein.py::test_a_draft_never_claims_a_filing` — makes a draft inside and outside the hours of the IRS and asserts the status text, the stored status `draft`, the same text in the stored record and the absence of the old claims.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R003` | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R003` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R003` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004` | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004` (a number of a wrong type or length is refused without its text) | n/a: the check needs no service | n/a: a call keeps no state | n/a: a refused call stores nothing | n/a: the same call gives the same draft text | n/a: the draft timeout is not changed | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R004` (the number never leaves the connector) | n/a: older stored drafts are not changed |
| `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005` | n/a: the status does not depend on the input | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005` (without the graph the answer is the same) | n/a: a call keeps no state | n/a: the draft is returned whole or not at all | `CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005` (each call gives a draft with the same status) | n/a: the draft timeout is not changed | n/a: the tool sends nothing outside | n/a: older stored drafts are not changed |
