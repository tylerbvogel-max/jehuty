"""Scheduled task: sync SAM.gov opportunities.

Matches the pattern used by archival.py — a standalone async function
that creates its own DB session, suitable for APScheduler.
"""

import logging

from app.services.sam_service import sync_opportunities

logger = logging.getLogger(__name__)


async def sync_sam_opportunities():
    """Fetch latest opportunities from SAM.gov and upsert into DB.

    Called by APScheduler on the configured interval.
    Silently skips if no API key is configured.
    """
    from app.config import settings

    if not settings.sam_api_key:
        logger.debug("SAM.gov sync skipped: no API key configured")
        return

    try:
        result = await sync_opportunities()
        logger.info(
            f"SAM.gov sync complete: {result['new']} new, "
            f"{result['updated']} updated, {result['total']} total"
        )
    except Exception as e:
        logger.error(f"SAM.gov sync failed: {e}")
