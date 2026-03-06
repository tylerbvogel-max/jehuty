"""API endpoints for SAM.gov opportunity radar."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.services import sam_service

router = APIRouter(prefix="/api/opportunities", tags=["opportunities"])


@router.get("/")
async def list_opportunities(db: AsyncSession = Depends(get_db)):
    """Return all active SAM.gov opportunities as JSON."""
    opps = await sam_service.get_active_opportunities(db)
    return [
        {
            "id": o.id,
            "notice_id": o.notice_id,
            "title": o.title,
            "solicitation_number": o.solicitation_number,
            "department": o.department,
            "agency": o.agency,
            "office": o.office,
            "naics_code": o.naics_code,
            "set_aside": o.set_aside,
            "notice_type": o.notice_type,
            "posted_date": o.posted_date.isoformat() if o.posted_date else None,
            "response_deadline": o.response_deadline.isoformat() if o.response_deadline else None,
            "description": o.description,
            "url": o.url,
            "place_of_performance": o.place_of_performance,
            "contact_name": o.contact_name,
            "contact_email": o.contact_email,
            "contact_phone": o.contact_phone,
            "first_seen_at": o.first_seen_at.isoformat() if o.first_seen_at else None,
            "last_synced_at": o.last_synced_at.isoformat() if o.last_synced_at else None,
        }
        for o in opps
    ]


@router.post("/sync")
async def trigger_sync():
    """Manually trigger a SAM.gov sync. Returns {new, updated, total}."""
    if not settings.sam_api_key:
        raise HTTPException(
            status_code=400,
            detail="No SAM.gov API key configured. Set JEHUTY_SAM_API_KEY environment variable. "
                   "Get a free key at https://api.sam.gov",
        )
    try:
        result = await sam_service.sync_opportunities()
        return result
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"SAM.gov sync failed: {e}")


@router.get("/digest", response_class=PlainTextResponse)
async def get_digest(db: AsyncSession = Depends(get_db)):
    """Return a markdown-formatted digest of active opportunities."""
    digest = await sam_service.generate_digest(db)
    return digest
