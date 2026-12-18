# Architectural Overview

The Legal Peripherals MCP package uses FastMCP to expose four domains to LLM agents. It
never fabricates a record: when a data source is not configured it says so.

1. **Secretary of State (SOS) lookup** (`legal_sos_entity_lookup`):
   - Backed by the OpenCorporates company registry, using the `us_<state>` jurisdiction
     code for any US state or territory.
   - A name search by default, or a direct fetch when a company number (`entity_id`) is given.
   - Needs `OPENCORPORATES_API_TOKEN`. Without it the tool returns a "not configured"
     notice and no record. Entities found are ingested into the knowledge graph
     unless `LEGAL_KG_INGEST=false`.

2. **EIN (Form SS-4) drafting and scheduling** (`legal_draft_ein_form`):
   - Validates the inputs (legal name up to 500 characters, an SS-4 business type such as
     `LLC` or `Corporation`, SSN as `NNN-NN-NNNN`, non-negative employee count) and
     drafts the SS-4 fields as structured text with the SSN masked.
   - Checks the IRS active window, Monday to Friday 7:00 AM to 10:00 PM Eastern. Inside
     it the draft is reported as filing immediately; outside it the draft is queued for
     the next weekday 7:00 AM. `BYPASS_IRS_FILING_HOURS=True` forces the active path
     (development only).
   - The drafted application is ingested into the knowledge graph unless
     `LEGAL_KG_INGEST=false`.

3. **Statute and charter templates** (`legal_lookup_statute_rules`):
   - Entity types are `LLC` and `Corporation`; the state is any US state or territory code.
   - Specific rules (voting, indemnification, capital contributions) and a charter
     template are bundled for DE (LLC and corporation), TX (LLC and corporation), and WY
     and NV (LLC). Any other state and entity type gets a generic fallback summary and
     template that points the reader to the local business organization code.
   - `legal_list_statute_coverage` reports exactly which pairs and topics are covered.

4. **Compliance and domain ontology lookup**:
   - The `legal_*` compliance tools (`legal_list_compliance_domains`,
     `legal_list_regulations`, `legal_get_regulation`, `legal_lookup_sector`,
     `legal_lookup_data_class`, `legal_gate_requirements`) answer structured queries from
     the bundled ontology: HIPAA, BSA/AML, OCC, Dodd-Frank, CFPB, FLSA, taxation and LLC
     frameworks, plus regulatory, employment, commercial, privacy, corporate and
     litigation practice-area modules.
   - No external API is called. The lookup reads the ontology with `rdflib`, which is
     the `ontology` extra (included in `all`); without it the tools degrade honestly
     rather than inventing answers.

Every lookup runs under a time limit (`SOS_TIMEOUT_SECONDS`, `EIN_TIMEOUT_SECONDS`,
`STATUTE_TIMEOUT_SECONDS`, each 30 seconds by default) and returns a short error string
on timeout or failure.
