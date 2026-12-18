"""What Legal Peripherals provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Look up which regulations apply to a business, check state business registries and "
        "statute rules, and draft an IRS EIN application."
    ),
    asks=(
        "Which regulations apply to a healthcare company that stores patient records?",
        "Is Acme Holdings LLC registered and in good standing in Delaware?",
        "What are the default rules for a Wyoming LLC on member voting?",
    ),
    example=ProfileExample(
        tool="legal_list_compliance_domains",
        arguments={},
        text="Lists the compliance domains the bundled regulation set covers; nothing is changed or filed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Regulations and compliance",
            can_do="Browse regulations, find the ones that apply to a sector or data class, and resolve what a compliance gate requires.",
            tools=(
                "legal_list_compliance_domains",
                "legal_list_regulations",
                "legal_get_regulation",
                "legal_lookup_sector",
                "legal_lookup_data_class",
                "legal_gate_requirements",
            ),
        ),
        ProfilePurpose(
            purpose="Business registries",
            can_do="Look up a business entity in a state Secretary of State registry and load what it finds into the knowledge graph.",
            tools=("legal_sos_entity_lookup", "legal_ingest_sos_entities"),
        ),
        ProfilePurpose(
            purpose="State statutes",
            can_do="Find the default statutory rules for a state, entity type and topic, and see which combinations are covered.",
            tools=("legal_lookup_statute_rules", "legal_list_statute_coverage"),
        ),
        ProfilePurpose(
            purpose="EIN filing",
            can_do="Draft IRS Form SS-4 for an EIN and schedule the filing for allowed hours, then store a drafted filing file.",
            tools=("legal_draft_ein_form", "legal_ingest_filing_file"),
        ),
    ),
    settings=(
        ProfileSetting(
            name="OPENCORPORATES_API_TOKEN",
            required=False,
            meaning="Token for the OpenCorporates registry; without it business-entity lookups report that they are not configured.",
            example="<your-opencorporates-token>",
        ),
        ProfileSetting(
            name="LEGAL_PERIPHERALS_BASE_URL",
            required=False,
            meaning="Base URL of a legal-peripherals service when you call one over the network.",
            example="https://example.com",
        ),
        ProfileSetting(
            name="LEGAL_PERIPHERALS_TOKEN",
            required=False,
            meaning="Token for that service.",
            example="<your-token>",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Legal Peripherals",
    profile=PROFILE,
    dashboard=DashboardCard(widget_type="legal_peripherals", name="Legal Peripherals", category="Business", icon="scale", env_prefix="LEGAL"),
)
