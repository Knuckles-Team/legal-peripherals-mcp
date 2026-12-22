"""Main FastMCP server and tool registration."""

import asyncio
import sys
from typing import Annotated, Any

from fastmcp.utilities.logging import get_logger
from mcp.types import ToolAnnotations
from pydantic import WithJsonSchema
from scion_sdk.config import load_config
from scion_sdk.connector import build_server
from scion_sdk.connector_identity import connector_version
from scion_sdk.mcp.tool_surface import register_tool_surface
from starlette.requests import Request
from starlette.responses import JSONResponse

from legal_peripherals_mcp.auth import get_client
from legal_peripherals_mcp.mcp.mcp_compliance import handle_compliance_lookup
from legal_peripherals_mcp.mcp.mcp_ein import handle_ein_draft
from legal_peripherals_mcp.mcp.mcp_sos import handle_sos_lookup
from legal_peripherals_mcp.mcp.mcp_statute import handle_statute_rules, statute_coverage

__version__ = connector_version("legal_peripherals_mcp")
logger = get_logger(name="legal_peripherals_mcp")

#: Annotations for a lookup that reads and changes nothing.
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True}


def register_sos_tools(mcp: Any) -> None:
    """Register the Secretary of State entity-lookup tool (tag: sos)."""

    @mcp.tool(annotations={**READ_ONLY, "openWorldHint": True})
    async def sos_entity_lookup(
        state: str, entity_name: str, entity_id: str | None = None, ctx: Any = None
    ) -> str:
        """Perform Secretary of State entity lookup across 50 states (scrapers for TX, DE, WY, NV, resilient fallback for others)."""
        client = get_client()
        return await handle_sos_lookup(
            state, entity_name, entity_id, client=client, ctx=ctx
        )


#: The tool writes only to the platform's own graph.
_OWN_STATE = ToolAnnotations(read_only_hint=False, destructive_hint=False)

#: The number of a responsible party. The text of an argument error repeats the
#: value, so the server takes every type and the tool itself checks the format.
PartyNumber = Annotated[
    Any,
    WithJsonSchema(
        {"type": "string", "description": "NNN-NN-NNNN. It is never shown or stored."}
    ),
]


def register_ein_tools(mcp: Any) -> None:
    """Register the IRS EIN drafting/filing tool (tag: ein)."""

    @mcp.tool(annotations=_OWN_STATE)
    async def draft_ein_form(
        # Not required by the signature: the error about a missing argument repeats
        # all the others, also the number. The tool refuses an empty name itself.
        legal_name: str = "",
        trade_name: str = "",
        responsible_party_ssn: PartyNumber = "",
        responsible_party_name: str = "",
        business_type: str = "LLC",
        mailing_address: str = "",
        county_state: str = "",
        reason_for_applying: str = "Started new business",
        first_date_wages_paid: str = "",
        max_employees: int = 0,
        closing_month_tax_year: str = "December",
        ctx: Any = None,
    ) -> str:
        """Draft IRS Form SS-4 and schedule EIN filing with off-hours compliance (Mon-Fri 7:00 AM - 10:00 PM EST)."""
        client = get_client()
        return await handle_ein_draft(
            legal_name=legal_name,
            trade_name=trade_name,
            responsible_party_ssn=responsible_party_ssn,
            responsible_party_name=responsible_party_name,
            business_type=business_type,
            mailing_address=mailing_address,
            county_state=county_state,
            reason_for_applying=reason_for_applying,
            first_date_wages_paid=first_date_wages_paid,
            max_employees=max_employees,
            closing_month_tax_year=closing_month_tax_year,
            client=client,
            ctx=ctx,
        )


def register_statute_tools(mcp: Any) -> None:
    """Register the state statute / charter-template lookup tool (tag: statute)."""

    @mcp.tool(annotations={**READ_ONLY, "openWorldHint": False})
    async def lookup_statute_rules(
        state: str, entity_type: str, topic: str, ctx: Any = None
    ) -> str:
        """Query state statutory default rules and retrieve corporate/LLC charter templates."""
        client = get_client()
        return await handle_statute_rules(
            state=state,
            entity_type=entity_type,
            topic=topic,
            client=client,
            ctx=ctx,
        )

    @mcp.tool(annotations={**READ_ONLY, "openWorldHint": False})
    async def legal_list_statute_coverage() -> dict:
        """List the states, entity types and topics that statute lookups answer from."""
        return statute_coverage()


def register_ingest_tools(mcp: Any) -> None:
    """Register Wire-First native KG ingestion tools (tag: ingest)."""

    @mcp.tool(annotations=_OWN_STATE)
    async def legal_ingest_sos_entities(
        state: str,
        entity_name: str,
        limit: int = 10,
        ctx: Any = None,
    ) -> dict:
        """Look up Secretary-of-State business entities and ingest them into the KG.

        Lists real OpenCorporates company records for ``state`` + ``entity_name`` and
        pushes them into medulla as typed ``:BusinessEntity`` (+ ``:Jurisdiction``
        / ``:incorporatedIn``) nodes via the fast engine client. Best-effort: returns
        ``{"ingested": None}`` when no engine or no OPENCORPORATES_API_TOKEN is set.
        CONCEPT:AU-KG.ingest.enterprise-source-extractor.
        """
        from legal_peripherals_mcp.kg_ingest import (
            ingest_sos_entities,
            search_companies,
        )

        entities = await asyncio.to_thread(
            search_companies, state, entity_name, limit=limit
        )
        if ctx:
            await ctx.info(f"Fetched {len(entities)} SOS entities for ingestion")
        result = await ingest_sos_entities(entities)
        return {"listed": len(entities), "entities": entities, "ingested": result}

    @mcp.tool(annotations=_OWN_STATE)
    async def legal_ingest_filing_file(
        file_path: str,
        filing_type: str = "legal_document",
        name: str = "",
        ctx: Any = None,
    ) -> dict:
        """Store a drafted filing file (e.g. drafts/*.txt) as a blob + :MediaAsset in the KG.

        Best-effort: returns ``{"ingested": None}`` when no engine is reachable.
        CONCEPT:AU-KG.ingest.list-durable-media.
        """
        from legal_peripherals_mcp.kg_media import ingest_filing_file

        result = await asyncio.to_thread(
            ingest_filing_file, file_path, filing_type=filing_type, name=name
        )
        return {"file": file_path, "ingested": result}


def register_compliance_tools(mcp: Any) -> None:
    """Register the compliance-ontology lookup tools, one per query (tag: compliance)."""

    lookup = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True}
    lookup["openWorldHint"] = False

    @mcp.tool(annotations=lookup)
    async def legal_list_compliance_domains(ctx: Any = None) -> dict:
        """List the domains the bundled compliance and domain ontology suite covers."""
        return await handle_compliance_lookup(action="list_domains", ctx=ctx)

    @mcp.tool(annotations=lookup)
    async def legal_list_regulations(
        sector: str = "", data_class: str = "", ctx: Any = None
    ) -> dict:
        """List regulations in the ontology suite, optionally filtered by sector or data class."""
        return await handle_compliance_lookup(
            action="list_regulations", sector=sector, data_class=data_class, ctx=ctx
        )

    @mcp.tool(annotations=lookup)
    async def legal_get_regulation(regulation: str, ctx: Any = None) -> dict:
        """Return a regulation's authority, obligations, controls, penalties and reporting requirements."""
        return await handle_compliance_lookup(
            action="regulation_detail", regulation=regulation, ctx=ctx
        )

    @mcp.tool(annotations=lookup)
    async def legal_lookup_sector(sector: str, ctx: Any = None) -> dict:
        """Return the regulations that apply to an economic sector."""
        return await handle_compliance_lookup(
            action="sector_lookup", sector=sector, ctx=ctx
        )

    @mcp.tool(annotations=lookup)
    async def legal_lookup_data_class(data_class: str, ctx: Any = None) -> dict:
        """Return the regulations and controls that apply to one data classification."""
        return await handle_compliance_lookup(
            action="dataclass_lookup", data_class=data_class, ctx=ctx
        )

    @mcp.tool(annotations=lookup)
    async def legal_gate_requirements(data_classes: str, ctx: Any = None) -> dict:
        """Resolve the regulations and controls a compliance gate requires for comma-separated data classes such as "PHI,PII"."""
        return await handle_compliance_lookup(
            action="gate_requirements", data_classes=data_classes, ctx=ctx
        )


def get_mcp_instance(*, command_args=None) -> Any:
    load_config()
    args, mcp = build_server("legal_peripherals_mcp", command_args=command_args)
    return mcp, args, list(mcp.middleware)


def register_server_surface(mcp: Any) -> None:
    """Reuse the existing health route and domain registrars without provider calls."""

    @mcp.custom_route("/health", methods=["GET"])
    async def health_check(request: Request) -> JSONResponse:
        return JSONResponse({"status": "OK"})

    registered_tags = register_tool_surface(
        mcp,
        service="legal-peripherals-mcp",
        tools_module=sys.modules[__name__],
    )
    logger.info("Registered condensed tool surfaces: count=%d", len(registered_tags))


def mcp_server() -> None:
    mcp, args, _middlewares = get_mcp_instance()
    print(f"Legal Peripherals MCP v{__version__}", file=sys.stderr)
    if args.transport == "streamable-http":
        mcp.run(transport="streamable-http", host=args.host, port=args.port)
    elif args.transport == "sse":
        mcp.run(transport="sse", host=args.host, port=args.port)
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    mcp_server()
