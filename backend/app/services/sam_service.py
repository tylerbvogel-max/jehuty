"""SAM.gov Contract Opportunities API integration.

Discovers small business aerospace contract opportunities and generates
a daily digest. Uses the free SAM.gov Opportunities API v2.

API docs: https://open.gsa.gov/api/get-opportunities-public-api/
"""

import asyncio
import logging
from datetime import datetime, timezone, timedelta
from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import async_session
from app.models import SamOpportunity

logger = logging.getLogger(__name__)

SAM_BASE_URL = "https://api.sam.gov/opportunities/v2/search"

# SAM.gov rate limit: ~10 requests/minute for public API keys
SAM_REQUEST_DELAY = 7  # seconds between requests to stay under rate limit

# Aerospace-relevant NAICS codes
NAICS_TARGETS = [
    "336411",  # Aircraft Manufacturing
    "336412",  # Aircraft Engine and Engine Parts Manufacturing
    "336413",  # Other Aircraft Parts and Auxiliary Equipment Manufacturing
    "336414",  # Guided Missile and Space Vehicle Manufacturing
    "336415",  # Guided Missile and Space Vehicle Propulsion Unit and Parts
    "332710",  # Machine Shops
    "332721",  # Precision Turned Product Manufacturing
    "332999",  # All Other Miscellaneous Fabricated Metal Product Manufacturing
    "541330",  # Engineering Services
    "541715",  # Research and Development in the Physical, Engineering, and Life Sciences
]

# Small business set-aside codes
SET_ASIDE_TARGETS = [
    "SBA",      # Small Business Set-Aside (Total)
    "SBP",      # Small Business Set-Aside (Partial)
    "8A",       # 8(a) Set-Aside (Total)
    "8AN",      # 8(a) Sole Source
    "HZC",      # HUBZone Set-Aside (Total)
    "HZS",      # HUBZone Sole Source
    "SDVOSBC",  # SDVOSB Set-Aside (Total)
    "SDVOSBS",  # SDVOSB Sole Source
    "WOSB",     # Women-Owned Small Business
]

# Notice types we care about
NOTICE_TYPES = "o,k,p,r"  # solicitation, combined synopsis, presolicitation, sources sought

NOTICE_TYPE_LABELS = {
    "o": "Solicitation",
    "k": "Combined Synopsis/Solicitation",
    "p": "Presolicitation",
    "r": "Sources Sought",
}


async def _fetch_page(
    client: httpx.AsyncClient,
    api_key: str,
    naics_code: str,
    posted_from: str,
    posted_to: str,
    offset: int = 0,
    limit: int = 1000,
) -> dict[str, Any]:
    """Fetch a single page of opportunities from SAM.gov for one NAICS code.

    No set-aside filter — we fetch ALL opportunities for the NAICS code and
    filter for small business set-asides client-side. This dramatically reduces
    API calls (10 instead of 90) to stay within the 10/day public rate limit.

    SAM.gov API constraints:
    - Only one NAICS code per request (comma-separated not supported)
    - Date range max is 1 year
    - Max 1000 results per page
    """
    params = {
        "api_key": api_key,
        "postedFrom": posted_from,
        "postedTo": posted_to,
        "ncode": naics_code,
        "limit": str(limit),
        "offset": str(offset),
    }

    resp = await client.get(SAM_BASE_URL, params=params)
    if resp.status_code == 429:
        logger.warning("SAM.gov rate limited (429). Waiting 90s before retry...")
        await asyncio.sleep(90)
        resp = await client.get(SAM_BASE_URL, params=params)
    resp.raise_for_status()
    return resp.json()


def _parse_opportunity(raw: dict[str, Any]) -> dict[str, Any]:
    """Parse a single SAM.gov opportunity into our model fields."""
    # Parse dates — SAM.gov uses various formats
    posted_date = _parse_date(raw.get("postedDate"))
    response_deadline = _parse_date(raw.get("responseDeadLine"))

    # Extract primary contact
    poc = raw.get("pointOfContact", [])
    contact = poc[0] if poc else {}

    # Build SAM.gov URL
    notice_id = raw.get("noticeId", "")
    url = f"https://sam.gov/opp/{notice_id}/view" if notice_id else None

    # Place of performance
    pop = raw.get("placeOfPerformance", {})
    pop_parts = []
    if pop.get("city", {}).get("name"):
        pop_parts.append(pop["city"]["name"])
    if pop.get("state", {}).get("name"):
        pop_parts.append(pop["state"]["name"])
    place_of_performance = ", ".join(pop_parts) if pop_parts else None

    return {
        "notice_id": notice_id,
        "title": raw.get("title", "Untitled"),
        "solicitation_number": raw.get("solicitationNumber"),
        "department": raw.get("department"),
        "agency": raw.get("subtierAgency") or raw.get("department"),
        "office": raw.get("office"),
        "naics_code": raw.get("naicsCode"),
        "set_aside": raw.get("typeOfSetAsideDescription") or raw.get("typeOfSetAside"),
        "notice_type": raw.get("type"),
        "posted_date": posted_date,
        "response_deadline": response_deadline,
        "description": raw.get("description", "")[:5000],  # Truncate long descriptions
        "url": url,
        "place_of_performance": place_of_performance,
        "contact_name": contact.get("fullName") or contact.get("title"),
        "contact_email": contact.get("email"),
        "contact_phone": contact.get("phone"),
    }


def _parse_date(date_str: str | None) -> datetime | None:
    """Parse SAM.gov date strings into timezone-aware datetime."""
    if not date_str:
        return None
    # SAM.gov uses multiple formats
    for fmt in [
        "%m/%d/%Y %I:%M %p",
        "%m/%d/%Y",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%d",
    ]:
        try:
            dt = datetime.strptime(date_str, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue
    return None


def _is_small_business_setaside(raw: dict[str, Any]) -> bool:
    """Check if an opportunity has a small business set-aside (client-side filter)."""
    set_aside_code = raw.get("typeOfSetAside") or ""
    return set_aside_code in SET_ASIDE_TARGETS


async def fetch_all_opportunities(
    api_key: str | None = None,
    verbose: bool = False,
    small_business_only: bool = True,
) -> list[dict[str, Any]]:
    """Fetch all matching opportunities across all NAICS codes.

    Strategy: Query by NAICS code only (no set-aside server filter), then
    filter for small business set-asides client-side. This uses only 10 API
    calls instead of 90 (10 NAICS × 9 set-asides), fitting within the
    public API key's 10/day rate limit.

    With SAM_REQUEST_DELAY between each, full scan takes ~70 seconds.
    """
    key = api_key or settings.sam_api_key
    if not key:
        raise ValueError(
            "No SAM.gov API key configured. "
            "Get a free key at https://api.sam.gov and set JEHUTY_SAM_API_KEY."
        )

    now = datetime.now(timezone.utc)
    posted_from = (now - timedelta(days=90)).strftime("%m/%d/%Y")
    posted_to = now.strftime("%m/%d/%Y")

    all_opportunities: dict[str, dict] = {}  # keyed by notice_id for dedup
    request_count = 0
    total_naics = len(NAICS_TARGETS)
    skipped_non_sb = 0

    async with httpx.AsyncClient(timeout=30) as client:
        for naics in NAICS_TARGETS:
            request_count += 1
            if verbose:
                print(f"  [{request_count}/{total_naics}] NAICS {naics}...", end=" ", flush=True)

            try:
                data = await _fetch_page(
                    client=client,
                    api_key=key,
                    naics_code=naics,
                    posted_from=posted_from,
                    posted_to=posted_to,
                )
            except httpx.HTTPStatusError as e:
                logger.warning(f"SAM.gov API error for NAICS {naics}: {e.response.status_code}")
                if verbose:
                    print(f"ERROR ({e.response.status_code})")
                if e.response.status_code == 429:
                    if verbose:
                        print("    Rate limited. Stopping to preserve remaining quota.")
                    logger.error("SAM.gov daily rate limit hit. Stopping scan.")
                    break  # Don't burn remaining quota
                continue
            except httpx.RequestError as e:
                logger.warning(f"SAM.gov request error for NAICS {naics}: {e}")
                if verbose:
                    print("NETWORK ERROR")
                continue

            raw_opps = data.get("opportunitiesData", [])
            total_in_resp = data.get("totalRecords", len(raw_opps))
            new_in_batch = 0
            sb_in_batch = 0

            for raw in raw_opps:
                # Client-side filter: only keep small business set-asides
                if small_business_only and not _is_small_business_setaside(raw):
                    skipped_non_sb += 1
                    continue

                sb_in_batch += 1
                parsed = _parse_opportunity(raw)
                nid = parsed["notice_id"]
                if nid and nid not in all_opportunities:
                    all_opportunities[nid] = parsed
                    new_in_batch += 1

            if verbose:
                if small_business_only:
                    print(f"{total_in_resp} total, {sb_in_batch} small business, {new_in_batch} new")
                else:
                    print(f"{total_in_resp} total, {new_in_batch} new")

            if raw_opps:
                logger.info(
                    f"SAM.gov: NAICS={naics} → {total_in_resp} total, "
                    f"{sb_in_batch} small business, {new_in_batch} new unique"
                )

            # Pagination: if totalRecords > limit, fetch remaining pages
            if total_in_resp > 1000:
                pages_remaining = (total_in_resp - 1000) // 1000 + 1
                for page in range(1, pages_remaining + 1):
                    if verbose:
                        print(f"    Page {page + 1}...", end=" ", flush=True)
                    await asyncio.sleep(SAM_REQUEST_DELAY)
                    request_count += 1
                    try:
                        page_data = await _fetch_page(
                            client=client,
                            api_key=key,
                            naics_code=naics,
                            posted_from=posted_from,
                            posted_to=posted_to,
                            offset=page * 1000,
                        )
                    except Exception as e:
                        logger.warning(f"Pagination error NAICS {naics} page {page}: {e}")
                        if verbose:
                            print("ERROR")
                        break
                    for raw in page_data.get("opportunitiesData", []):
                        if small_business_only and not _is_small_business_setaside(raw):
                            continue
                        parsed = _parse_opportunity(raw)
                        nid = parsed["notice_id"]
                        if nid and nid not in all_opportunities:
                            all_opportunities[nid] = parsed
                    if verbose:
                        print("done")

            # Rate limiting between NAICS codes
            if request_count < total_naics:
                await asyncio.sleep(SAM_REQUEST_DELAY)

    if verbose and small_business_only:
        print(f"\n  Filtered out {skipped_non_sb} non-small-business opportunities")

    logger.info(
        f"SAM.gov scan complete: {len(all_opportunities)} unique SB opportunities "
        f"from {request_count} API calls"
    )
    return list(all_opportunities.values())


async def sync_opportunities(api_key: str | None = None) -> dict[str, int]:
    """Fetch from SAM.gov and upsert into database. Returns counts."""
    opportunities = await fetch_all_opportunities(api_key)

    new_count = 0
    updated_count = 0
    now = datetime.now(timezone.utc)

    async with async_session() as db:
        for opp in opportunities:
            notice_id = opp["notice_id"]
            result = await db.execute(
                select(SamOpportunity).where(SamOpportunity.notice_id == notice_id)
            )
            existing = result.scalar_one_or_none()

            if existing:
                # Update fields that may have changed
                for field in [
                    "title", "solicitation_number", "department", "agency",
                    "office", "naics_code", "set_aside", "notice_type",
                    "posted_date", "response_deadline", "description", "url",
                    "place_of_performance", "contact_name", "contact_email",
                    "contact_phone",
                ]:
                    setattr(existing, field, opp[field])
                existing.last_synced_at = now
                existing.active = True
                updated_count += 1
            else:
                record = SamOpportunity(
                    **opp,
                    active=True,
                    first_seen_at=now,
                    last_synced_at=now,
                )
                db.add(record)
                new_count += 1

        # Mark stale opportunities as inactive (not seen in this sync)
        seen_ids = {o["notice_id"] for o in opportunities}
        stale_result = await db.execute(
            select(SamOpportunity).where(
                SamOpportunity.active.is_(True),
                SamOpportunity.notice_id.notin_(seen_ids) if seen_ids else SamOpportunity.active.is_(True),
            )
        )
        for stale in stale_result.scalars().all():
            # Only deactivate if stale for >7 days
            if stale.last_synced_at and (now - stale.last_synced_at) > timedelta(days=7):
                stale.active = False

        await db.commit()

        # Get total active count
        total_result = await db.execute(
            select(SamOpportunity).where(SamOpportunity.active.is_(True))
        )
        total = len(total_result.scalars().all())

    logger.info(f"SAM.gov sync: {new_count} new, {updated_count} updated, {total} total active")
    return {"new": new_count, "updated": updated_count, "total": total}


async def get_active_opportunities(db: AsyncSession) -> list[SamOpportunity]:
    """Return all active opportunities, ordered by response deadline."""
    result = await db.execute(
        select(SamOpportunity)
        .where(SamOpportunity.active.is_(True))
        .order_by(SamOpportunity.response_deadline.asc().nullslast())
    )
    return list(result.scalars().all())


async def generate_digest(db: AsyncSession) -> str:
    """Generate a markdown digest of active opportunities.

    Groups into: New This Week | Closing Soon | All Active
    """
    now = datetime.now(timezone.utc)
    one_week_ago = now - timedelta(days=7)
    two_weeks_out = now + timedelta(days=14)

    result = await db.execute(
        select(SamOpportunity)
        .where(SamOpportunity.active.is_(True))
        .order_by(SamOpportunity.response_deadline.asc().nullslast())
    )
    all_opps = list(result.scalars().all())

    if not all_opps:
        return "# SAM.gov Opportunity Digest\n\n*No active opportunities found. Run a sync first.*\n"

    new_this_week = [o for o in all_opps if o.first_seen_at and o.first_seen_at >= one_week_ago]
    closing_soon = [
        o for o in all_opps
        if o.response_deadline and now <= o.response_deadline <= two_weeks_out
    ]

    lines = [
        "# SAM.gov Opportunity Digest",
        f"*Generated: {now.strftime('%Y-%m-%d %H:%M UTC')}*",
        f"*Total active opportunities: {len(all_opps)}*",
        "",
    ]

    if new_this_week:
        lines.append(f"## 🆕 New This Week ({len(new_this_week)})")
        lines.append("")
        for opp in new_this_week:
            lines.extend(_format_opportunity(opp))
        lines.append("")

    if closing_soon:
        lines.append(f"## ⏰ Closing Soon ({len(closing_soon)})")
        lines.append("")
        for opp in closing_soon:
            lines.extend(_format_opportunity(opp))
        lines.append("")

    lines.append(f"## 📋 All Active ({len(all_opps)})")
    lines.append("")
    for opp in all_opps:
        lines.extend(_format_opportunity(opp, brief=True))

    return "\n".join(lines)


def _format_opportunity(opp: SamOpportunity, brief: bool = False) -> list[str]:
    """Format a single opportunity as markdown lines."""
    deadline = opp.response_deadline.strftime("%Y-%m-%d") if opp.response_deadline else "TBD"
    notice_label = NOTICE_TYPE_LABELS.get(opp.notice_type or "", opp.notice_type or "Unknown")
    url = opp.url or "N/A"

    if brief:
        return [
            f"- **{opp.title}** | {opp.agency or 'N/A'} | "
            f"NAICS {opp.naics_code or 'N/A'} | "
            f"Due: {deadline} | "
            f"[View]({url})",
        ]

    lines = [
        f"### {opp.title}",
        f"- **Agency:** {opp.agency or 'N/A'} ({opp.department or 'N/A'})",
        f"- **Type:** {notice_label} | **Set-Aside:** {opp.set_aside or 'N/A'}",
        f"- **NAICS:** {opp.naics_code or 'N/A'} | **Sol#:** {opp.solicitation_number or 'N/A'}",
        f"- **Deadline:** {deadline}",
    ]
    if opp.place_of_performance:
        lines.append(f"- **Location:** {opp.place_of_performance}")
    if opp.contact_name or opp.contact_email:
        contact_parts = []
        if opp.contact_name:
            contact_parts.append(opp.contact_name)
        if opp.contact_email:
            contact_parts.append(opp.contact_email)
        if opp.contact_phone:
            contact_parts.append(opp.contact_phone)
        lines.append(f"- **Contact:** {' / '.join(contact_parts)}")
    lines.append(f"- **Link:** [SAM.gov]({url})")
    lines.append("")
    return lines
