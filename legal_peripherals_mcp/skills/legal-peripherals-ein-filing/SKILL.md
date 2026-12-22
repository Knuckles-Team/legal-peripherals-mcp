---
name: legal-peripherals-ein-filing
skill_type: skill
description: >-
  Draft an IRS Form SS-4 (Employer Identification Number application) over the legal-peripherals-mcp MCP server and store the draft in the knowledge graph as an :EINApplication linked to its :BusinessEntity. The tool sends nothing to the IRS. Use when the agent must prepare an EIN application for a new LLC / corporation / trust that a person then files.
license: MIT
tags: [legal-peripherals, ein, ss4, irs, filing, kg-ingest, mcp]
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---

# Legal Peripherals — EIN (Form SS-4) Filing

Scope: Draft an IRS Form SS-4 (Employer Identification Number application) over the legal-peripherals-mcp MCP server and store the draft in the knowledge graph as an :EINApplication linked to its :BusinessEntity. The tool sends nothing to the IRS. Use when the agent must prepare an EIN application for a new LLC / corporation / trust that a person then files. Do NOT use for looking up an existing company (legal-peripherals-entity-lookup) or reading statutory rules / charter templates (legal-peripherals-statute-lookup).

Prepare an IRS **Form SS-4** Employer Identification Number application
via the **`legal-peripherals-mcp`** MCP server. The tool writes an SS-4 draft and
sends nothing. A person files the application. The draft also says whether the IRS takes
online applications now (Mon–Fri 7:00 AM – 10:00 PM ET) or when it does again.

## When to use
- Prepare an EIN application for a new business entity (LLC, corporation, trust, etc.).
- Produce a review-ready SS-4 draft that shows no digit of the responsible party's SSN.

## When NOT to use
- Verifying / searching an existing registered company → `legal-peripherals-entity-lookup`.
- Statutory default rules or charter/operating-agreement templates →
  `legal-peripherals-statute-lookup`.
- Sending an application to the IRS. This tool only writes a draft.

## Prerequisites & environment
Connect via the `mcp-client` skill against the **`legal-peripherals-mcp`** MCP server.

| Variable | Required | Notes |
|----------|----------|-------|
| `EIN_TIMEOUT_SECONDS` | optional | Per-draft timeout (default 30) |
| `LEGAL_KG_INGEST` | optional | `true` (default) auto-ingests each draft into the KG; set `false` to disable |

## Steps

1. Collect the required `legal_name` and a valid `business_type` (LLC, Corporation, S Corporation, Partnership, Sole Proprietor, Trust, Estate, Non-Profit, Church, Government, Other). Verify the type is one of the accepted values.
2. Call `draft_ein_form`(legal_name, business_type, responsible_party_name, responsible_party_ssn, county_state, reason_for_applying). Verify the draft is returned with the SSN shown as `set`.
3. Read the status in the result. Inspect the working notes with `grep -n "^- " drafts/review-notes.md`. Verify it says `DRAFT, NOT FILED`.
4. Persist the rendered draft with `legal_ingest_filing_file`(file_path="drafts/ein_ss4_draft.txt", filing_type="ss4_ein"). Verify the response reports a blob and a `:MediaAsset`.
5. Give the draft to the user, who files it with the IRS. Inspect the working notes with `grep -n "^- " drafts/review-notes.md`. Verify the user knows that nothing was filed yet.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Validation error on `business_type` | Value not an accepted SS-4 type | Resubmit `draft_ein_form` with one of the listed accepted values |
| The user believes the application was filed | The draft was read as a receipt | Say that nothing was sent and that the user files the application |
| KG ingestion error propagates | Engine or validation failure with `LEGAL_KG_INGEST=true` | Fix the reported engine error, or set `LEGAL_KG_INGEST=false` to draft without ingestion |

## Tools & actions
| Tool | Purpose |
|------|---------|
| `draft_ein_form` | Draft an SS-4; it is not filed |
| `legal_ingest_filing_file` | Wire-First: store a rendered filing file (e.g. `drafts/ein_ss4_draft.txt`) as a blob + `:MediaAsset` in the KG |

### Key parameters
- `legal_name` (required) — exact legal name of the entity.
- `business_type` — one of LLC, Corporation, S Corporation, Partnership, Sole Proprietor,
  Trust, Estate, Non-Profit, Church, Government, Other (default `LLC`).
- `responsible_party_ssn` / `responsible_party_name`, `trade_name`, `mailing_address`,
  `county_state`, `reason_for_applying`, `first_date_wages_paid`, `max_employees`,
  `closing_month_tax_year`.

## Recipes
Draft an SS-4 for a new Wyoming LLC:
```
draft_ein_form(legal_name="Acme Holdings LLC", business_type="LLC",
               responsible_party_name="Jane Doe", responsible_party_ssn="000-00-0000",
               county_state="Laramie, WY", reason_for_applying="Started new business")
```
Persist a produced draft file as a durable blob in the KG:
```
legal_ingest_filing_file(file_path="drafts/ein_ss4_draft.txt", filing_type="ss4_ein")
```

## Native KG ingestion
Every draft auto-ingests (unless `LEGAL_KG_INGEST=false`):
- the application → an `:EINApplication` node (id `legal:einapplication:<slug>`), a subclass of
  `:RegulatoryFiling`, carrying `filingType=ss4_ein`, `filingAgency=IRS`, `filingStatus`,
  `business_type`, and the rendered draft `text`.
- the entity → a `:BusinessEntity` node with an `:appliesForEntity` link.

Rendered filing **files** (the `drafts/*.txt` artifacts) are stored as content-addressed
**blobs** with a `:MediaAsset` node via `legal_ingest_filing_file`.

## Gotchas
- The draft says only whether the SSN is `set` or `not set`. No digit of it is returned, stored or logged; write it into the form by hand.
- `filingStatus` of a stored draft is always `draft`. The tool cannot know whether the user filed it.
- When ingestion is enabled, engine, validation, and transaction failures propagate.
- `business_type` must be one of the accepted SS-4 values or the tool returns a validation error.

## Related
- `legal-peripherals-entity-lookup` — verify the entity before drafting.
- `legal-peripherals-statute-lookup` — charter/operating-agreement templates for the entity.
- `mcp-client` — connect to and invoke the MCP server.
