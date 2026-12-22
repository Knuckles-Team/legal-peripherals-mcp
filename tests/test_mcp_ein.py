import zoneinfo
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from legal_peripherals_mcp.mcp.mcp_ein import (
    get_next_filing_time,
    handle_ein_draft,
    is_irs_active,
)


@pytest.mark.concept("LEGAL-002")
def test_is_irs_active():
    """Verify IRS active hours rule (Mon-Fri 7:00 AM - 10:00 PM EST)."""
    eastern = zoneinfo.ZoneInfo("America/New_York")

    # Active hours: Wednesday at 10:00 AM EST
    active_dt = datetime(2026, 5, 27, 10, 0, 0, tzinfo=eastern)
    assert is_irs_active(active_dt) is True

    # Weekend: Saturday at 10:00 AM EST
    weekend_dt = datetime(2026, 5, 30, 10, 0, 0, tzinfo=eastern)
    assert is_irs_active(weekend_dt) is False

    # Off-hours weekday: Wednesday at 11:00 PM EST
    off_hours_dt = datetime(2026, 5, 27, 23, 0, 0, tzinfo=eastern)
    assert is_irs_active(off_hours_dt) is False


@pytest.mark.concept("LEGAL-002")
def test_get_next_filing_time():
    """Verify next filing hour calculation."""
    eastern = zoneinfo.ZoneInfo("America/New_York")

    # Off-hours weekday: Wednesday at 11:00 PM EST -> next should be Thursday at 7:00 AM EST
    dt = datetime(2026, 5, 27, 23, 0, 0, tzinfo=eastern)
    next_time = get_next_filing_time(dt)
    assert next_time.weekday() == 3  # Thursday
    assert next_time.hour == 7
    assert next_time.minute == 0


@pytest.mark.concept("LEGAL-002")
@pytest.mark.asyncio
async def test_handle_ein_draft_active_hours():
    """Verify EIN drafting behavior when filing is active."""
    mock_ctx = MagicMock()
    mock_ctx.info = AsyncMock()

    # Force weekday daytime in Eastern zone for current datetime
    active_now = datetime(2026, 5, 27, 10, 0, 0, tzinfo=zoneinfo.ZoneInfo("UTC"))

    with patch("legal_peripherals_mcp.mcp.mcp_ein.datetime") as mock_datetime:
        mock_datetime.now.return_value = active_now
        # Patch is_irs_active directly for safety
        with patch(
            "legal_peripherals_mcp.mcp.mcp_ein.is_irs_active", return_value=True
        ):
            res = await handle_ein_draft(
                legal_name="Test LLC",
                trade_name="Testy",
                responsible_party_ssn="000-00-0000",
                responsible_party_name="Jane Doe",
                ctx=mock_ctx,
            )
            assert "Test LLC" in res
            assert "Jane Doe" in res
            assert "DRAFT, NOT FILED" in res
            assert "open now" in res


@pytest.mark.concept("LEGAL-002")
@pytest.mark.asyncio
async def test_handle_ein_draft_off_hours():
    """The draft names the time when the IRS takes online applications again."""
    mock_ctx = MagicMock()
    mock_ctx.info = AsyncMock()

    off_hours_now = datetime(2026, 5, 27, 23, 0, 0, tzinfo=zoneinfo.ZoneInfo("UTC"))

    with patch("legal_peripherals_mcp.mcp.mcp_ein.datetime") as mock_datetime:
        mock_datetime.now.return_value = off_hours_now
        with patch(
            "legal_peripherals_mcp.mcp.mcp_ein.is_irs_active", return_value=False
        ):
            res = await handle_ein_draft(
                legal_name="Test LLC",
                trade_name="Testy",
                responsible_party_ssn="000-00-0000",
                responsible_party_name="Jane Doe",
                ctx=mock_ctx,
            )
            assert "Test LLC" in res
            assert "DRAFT, NOT FILED" in res
            assert "closed, opens at 2026-05-28T07:00:00-04:00" in res


# spec: CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005
@pytest.mark.spec("CONN-LEGAL-PERIPHERALS-MCP-CONNECTOR-CONTENT-R005")
@pytest.mark.asyncio
@pytest.mark.parametrize("open_now", [True, False])
async def test_a_draft_never_claims_a_filing(monkeypatch, open_now):
    """The answer and the stored draft say that nothing was sent."""
    stored = []

    async def store(legal_name, **fields):
        stored.append(fields)

    monkeypatch.setenv("LEGAL_KG_INGEST", "true")
    monkeypatch.setattr("legal_peripherals_mcp.kg_ingest.ingest_ein_application", store)
    monkeypatch.setattr(
        "legal_peripherals_mcp.mcp.mcp_ein.is_irs_active", lambda _now: open_now
    )
    res = await handle_ein_draft(legal_name="Test LLC")
    assert "Status: DRAFT, NOT FILED" in res
    assert "Nothing was sent to the IRS. A person must file this application." in res
    assert [fields["filing_status"] for fields in stored] == ["draft"]
    assert stored[0]["draft_text"] == res
    for claim in ("FILING IMMEDIATELY", "QUEUED", "Submit", "Scheduled"):
        assert claim not in res
