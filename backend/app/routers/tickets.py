from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import (
    TicketCreate, TicketUpdate, TicketResponse, TicketAddTag,
    TicketCommentCreate, TicketCommentResponse, TicketTaggedRoleResponse,
    VALID_TICKET_TYPES, VALID_PRIORITIES, VALID_TICKET_STATUSES, VALID_ROLES,
)
from app.services import ticket_service
from app.services import debate_service
from app.services import spec_service

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("/", response_model=TicketResponse)
async def create_ticket(data: TicketCreate, db: AsyncSession = Depends(get_db)):
    if data.ticket_type not in VALID_TICKET_TYPES:
        raise HTTPException(status_code=400, detail=f"Invalid ticket_type. Must be one of: {VALID_TICKET_TYPES}")
    if data.priority not in VALID_PRIORITIES:
        raise HTTPException(status_code=400, detail=f"Invalid priority. Must be one of: {VALID_PRIORITIES}")
    for role in data.tagged_roles:
        if role not in VALID_ROLES:
            raise HTTPException(status_code=400, detail=f"Invalid tagged role: {role}")
    return await ticket_service.create_ticket(db, data)


@router.get("/", response_model=list[TicketResponse])
async def list_tickets(
    status: str | None = None,
    priority: str | None = None,
    ticket_type: str | None = None,
    to_role: str | None = None,
    tagged_role: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await ticket_service.get_all_tickets(
        db, status=status, priority=priority, ticket_type=ticket_type,
        to_role=to_role, tagged_role=tagged_role,
    )


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: str, db: AsyncSession = Depends(get_db)):
    ticket = await ticket_service.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.patch("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(ticket_id: str, data: TicketUpdate, db: AsyncSession = Depends(get_db)):
    if data.status is not None and data.status not in VALID_TICKET_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {VALID_TICKET_STATUSES}")
    if data.priority is not None and data.priority not in VALID_PRIORITIES:
        raise HTTPException(status_code=400, detail=f"Invalid priority. Must be one of: {VALID_PRIORITIES}")
    if data.ticket_type is not None and data.ticket_type not in VALID_TICKET_TYPES:
        raise HTTPException(status_code=400, detail=f"Invalid ticket_type. Must be one of: {VALID_TICKET_TYPES}")
    ticket = await ticket_service.update_ticket(db, ticket_id, data)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.delete("/{ticket_id}")
async def delete_ticket(ticket_id: str, db: AsyncSession = Depends(get_db)):
    deleted = await ticket_service.delete_ticket(db, ticket_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"ok": True}


# ─── Debate ──────────────────────────────────────────────────────────────────

@router.post("/{ticket_id}/debate")
async def trigger_debate(
    ticket_id: str,
    rounds: int = Query(default=3, ge=1, le=10),
    db: AsyncSession = Depends(get_db),
):
    ticket = await ticket_service.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    tagged_roles = [t.role for t in ticket.tagged_roles]
    if len(tagged_roles) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 tagged roles for debate")
    await debate_service.start_ticket_debate(ticket_id, tagged_roles, rounds)
    return {"ok": True, "ticket_id": ticket_id, "rounds": rounds, "roles": tagged_roles}


# ─── Tagged Roles ────────────────────────────────────────────────────────────

@router.post("/{ticket_id}/tags", response_model=TicketTaggedRoleResponse)
async def add_tag(ticket_id: str, data: TicketAddTag, db: AsyncSession = Depends(get_db)):
    if data.role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role: {data.role}")
    tag = await ticket_service.add_tagged_role(db, ticket_id, data.role, notify=data.notify)
    if not tag:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return tag


@router.delete("/{ticket_id}/tags/{role}")
async def remove_tag(ticket_id: str, role: str, db: AsyncSession = Depends(get_db)):
    removed = await ticket_service.remove_tagged_role(db, ticket_id, role)
    if not removed:
        raise HTTPException(status_code=404, detail="Ticket or tag not found")
    return {"ok": True}


# ─── Comments ────────────────────────────────────────────────────────────────

@router.post("/{ticket_id}/comments", response_model=TicketCommentResponse)
async def add_comment(ticket_id: str, data: TicketCommentCreate, db: AsyncSession = Depends(get_db)):
    comment = await ticket_service.add_comment(db, ticket_id, data)
    if not comment:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return comment


@router.get("/{ticket_id}/comments", response_model=list[TicketCommentResponse])
async def list_comments(ticket_id: str, db: AsyncSession = Depends(get_db)):
    return await ticket_service.get_comments(db, ticket_id)


# ─── Action Specs ───────────────────────────────────────────────────────────

@router.post("/{ticket_id}/spec/approve")
async def approve_spec(ticket_id: str, db: AsyncSession = Depends(get_db)):
    ticket = await ticket_service.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.spec_status != "ready":
        raise HTTPException(status_code=400, detail=f"Spec not ready (status: {ticket.spec_status})")
    import asyncio
    asyncio.create_task(spec_service.approve_spec(ticket_id))
    return {"ok": True, "ticket_id": ticket_id}


@router.post("/{ticket_id}/spec/reject")
async def reject_spec(ticket_id: str, db: AsyncSession = Depends(get_db)):
    ticket = await ticket_service.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.spec_status not in ("ready", "executed"):
        raise HTTPException(status_code=400, detail=f"No spec to reject (status: {ticket.spec_status})")
    await spec_service.reject_spec(ticket_id)
    return {"ok": True, "ticket_id": ticket_id}


@router.post("/{ticket_id}/spec/regenerate")
async def regenerate_spec(ticket_id: str, db: AsyncSession = Depends(get_db)):
    ticket = await ticket_service.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.spec_status in ("generating", "executing"):
        raise HTTPException(status_code=400, detail=f"Spec already in progress (status: {ticket.spec_status})")
    import asyncio
    asyncio.create_task(spec_service.generate_action_spec(ticket_id))
    return {"ok": True, "ticket_id": ticket_id}
