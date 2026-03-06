"""Neuron graph management endpoints."""
import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Neuron
from app.schemas import NeuronResponse, NeuronUpdateRequest, NeuronStatsResponse
from app.services import neuron_service, rag_service
from app.services.agent_service import get_available_skills

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/neurons", tags=["neurons"])


@router.post("/decompose/{skill_key}")
async def decompose_skill(skill_key: str, db: AsyncSession = Depends(get_db)):
    """Trigger LLM decomposition of a SKILL.md into neurons."""
    available = get_available_skills()
    if skill_key not in available:
        raise HTTPException(404, f"Skill '{skill_key}' not found. Available: {available}")

    neurons = await neuron_service.decompose_skill(db, skill_key)
    return {
        "skill_key": skill_key,
        "neurons_created": len(neurons),
        "neurons": [{"id": n.id, "label": n.label, "node_type": n.node_type} for n in neurons],
    }


@router.post("/decompose-all")
async def decompose_all(db: AsyncSession = Depends(get_db)):
    """Decompose all skills that haven't been decomposed yet."""
    available = get_available_skills()
    results = await neuron_service.decompose_all_skills(db, available)
    return {
        "results": results,
        "total_created": sum(results.values()),
    }


@router.get("/tree")
async def get_tree(
    skill_origin: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Return neuron hierarchy as nested JSON for visualization."""
    return await neuron_service.get_neuron_tree(db, skill_origin)


@router.get("/stats", response_model=NeuronStatsResponse)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Return neuron graph statistics."""
    return await neuron_service.get_neuron_stats(db)


@router.get("/{neuron_id}", response_model=NeuronResponse)
async def get_neuron(neuron_id: str, db: AsyncSession = Depends(get_db)):
    """Return a single neuron by ID."""
    neuron = await db.get(Neuron, neuron_id)
    if not neuron:
        raise HTTPException(404, "Neuron not found")
    return neuron


@router.patch("/{neuron_id}", response_model=NeuronResponse)
async def update_neuron(
    neuron_id: str,
    data: NeuronUpdateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Edit a neuron's label, content, or summary (human review)."""
    neuron = await db.get(Neuron, neuron_id)
    if not neuron:
        raise HTTPException(404, "Neuron not found")

    if data.label is not None:
        neuron.label = data.label
    if data.content is not None:
        neuron.content = data.content
    if data.summary is not None:
        neuron.summary = data.summary

    await db.commit()
    await db.refresh(neuron)

    # Re-index in ChromaDB if this is a leaf
    if neuron.node_type == "leaf":
        try:
            await rag_service.index_single_leaf(db, neuron)
        except Exception as e:
            logger.warning(f"Failed to re-index neuron in ChromaDB: {e}")

    return neuron


# ---------------------------------------------------------------------------
# RAG endpoints
# ---------------------------------------------------------------------------

@router.post("/rag/index")
async def rag_index(db: AsyncSession = Depends(get_db)):
    """Rebuild the full vector index from all active leaf neurons."""
    count = await rag_service.index_all_leaves(db)
    return {"indexed": count}


@router.get("/rag/search")
async def rag_search(
    q: str = Query(..., min_length=1),
    skill_origin: str | None = None,
    top_k: int = 10,
):
    """Semantic search over indexed leaf neurons."""
    skill_keys = [skill_origin] if skill_origin else None
    hits = rag_service.query_similar_leaves(q, skill_keys=skill_keys, top_k=top_k)
    return {"query": q, "results": hits}


@router.get("/rag/stats")
async def rag_stats():
    """Return ChromaDB collection document count."""
    return rag_service.get_rag_stats()
