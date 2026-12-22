# Architectural Overview

The Legal Peripherals MCP package use FastMCP to expose three core domains to LLM agents:

1. **Secretary of State (SOS) Crawlers**:
   - Uses Playwright to query state business registry pages dynamically.
   - Provides pre-configured crawling pipelines for TX, DE, NV, and WY.
   - Says that the lookup is unavailable when no source is configured; no result is invented.

2. **EIN (Form SS-4) drafts**:
   - Drafts the IRS Form SS-4 fields as structured outputs.
   - Sends nothing to the IRS: a person files the application.
   - Says whether the IRS takes online applications now (Mon-Fri, 7am - 10pm EST) or when it does again.

3. **Statute Catalog**:
   - Contains precise corporate / LLC statutes across all 50 US states.
   - Maps standard organizational charter templates for drafting company filings.
