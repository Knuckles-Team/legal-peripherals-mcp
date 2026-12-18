# Legal Peripherals

[Pages](https://knuckles-team.github.io/legal-peripherals-mcp/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=legal-peripherals-mcp) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/legal-peripherals-mcp)](https://pypi.org/project/legal-peripherals-mcp/) [![License](https://img.shields.io/pypi/l/legal-peripherals-mcp)](LICENSE) [![CI](https://github.com/Knuckles-Team/legal-peripherals-mcp/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/legal-peripherals-mcp/actions/workflows/connector.yml)

Look up which regulations apply to a business, check state business registries and statute rules, and draft an IRS EIN application.

## What you can ask

- Which regulations apply to a healthcare company that stores patient records?
- Is Acme Holdings LLC registered and in good standing in Delaware?
- What are the default rules for a Wyoming LLC on member voting?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Legal Peripherals tools")`. Arbora serves this connector as the fleet server `legal-peripherals-mcp`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `legal-peripherals-mcp`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install legal-peripherals-mcp
legal-peripherals-mcp --transport stdio
```

## Example

Lists the compliance domains the bundled regulation set covers; nothing is changed or filed.

```python
act(
    op="fleet.call",
    params={
        "server": "legal-peripherals-mcp",
        "tool": "legal_list_compliance_domains",
        "arguments": {},
    },
)
```

## Tools by purpose

12 tools; 9 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Regulations and compliance | Browse regulations, find the ones that apply to a sector or data class, and resolve what a compliance gate requires. | none |
| Business registries | Look up a business entity in a state Secretary of State registry and load what it finds into the knowledge graph. | `legal_ingest_sos_entities` |
| State statutes | Find the default statutory rules for a state, entity type and topic, and see which combinations are covered. | none |
| EIN filing | Draft IRS Form SS-4 for an EIN and schedule the filing for allowed hours, then store a drafted filing file. | `legal_draft_ein_form`, `legal_ingest_filing_file` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `OPENCORPORATES_API_TOKEN` | no | Token for the OpenCorporates registry; without it business-entity lookups report that they are not configured. |
| `LEGAL_PERIPHERALS_BASE_URL` | no | Base URL of a legal-peripherals service when you call one over the network. |
| `LEGAL_PERIPHERALS_TOKEN` | no | Token for that service. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
