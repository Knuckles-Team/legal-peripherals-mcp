"""What Legal Peripherals provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Legal Peripherals",
    dashboard=DashboardCard(widget_type="legal_peripherals", name="Legal Peripherals", category="Business", icon="scale", env_prefix="LEGAL"),
)
