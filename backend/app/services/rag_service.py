"""Vector RAG service — ChromaDB + fastembed for semantic neuron retrieval.

Provides semantic search over decomposed neuron leaves as a drop-in
alternative to the keyword + activation scoring in neuron_service.
"""
import logging
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Neuron

logger = logging.getLogger(__name__)

# Lazy-init singletons
_embedding_model = None
_chroma_client = None
_collection = None


def _persist_dir() -> str:
    """Resolve ChromaDB persist directory (relative to backend/)."""
    p = Path(__file__).parent.parent.parent / settings.chromadb_persist_dir
    p.mkdir(parents=True, exist_ok=True)
    return str(p)


def get_embedding_model():
    """Lazy-init fastembed TextEmbedding singleton."""
    global _embedding_model
    if _embedding_model is None:
        from fastembed import TextEmbedding
        logger.info(f"Loading embedding model: {settings.embedding_model}")
        _embedding_model = TextEmbedding(model_name=settings.embedding_model)
        logger.info("Embedding model loaded.")
    return _embedding_model


def get_collection():
    """Lazy-init ChromaDB PersistentClient + neuron_leaves collection."""
    global _chroma_client, _collection
    if _collection is None:
        import chromadb
        _chroma_client = chromadb.PersistentClient(path=_persist_dir())
        _collection = _chroma_client.get_or_create_collection(
            name="neuron_leaves",
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(f"ChromaDB collection ready: {_collection.count()} documents")
    return _collection


def _build_document(neuron: Neuron) -> str:
    """Build the text document for embedding from a neuron's fields."""
    parts = [neuron.label]
    if neuron.summary:
        parts.append(neuron.summary)
    if neuron.content:
        parts.append(neuron.content)
    return " | ".join(parts)


async def index_all_leaves(db: AsyncSession) -> int:
    """Load all active leaf neurons from SQLite, embed and upsert into ChromaDB.

    Returns the number of indexed documents.
    """
    result = await db.execute(
        select(Neuron).where(
            Neuron.node_type == "leaf",
            Neuron.is_active == True,  # noqa: E712
        )
    )
    leaves = list(result.scalars().all())
    if not leaves:
        logger.info("No leaves to index.")
        return 0

    collection = get_collection()
    model = get_embedding_model()

    # Process in batches
    batch_size = 64
    total = 0
    for i in range(0, len(leaves), batch_size):
        batch = leaves[i:i + batch_size]
        documents = [_build_document(n) for n in batch]
        ids = [n.id for n in batch]
        metadatas = [
            {
                "neuron_id": n.id,
                "skill_origin": n.skill_origin or "",
                "label": n.label,
                "layer": n.layer,
                "parent_id": n.parent_id or "",
            }
            for n in batch
        ]

        # Generate embeddings
        embeddings = list(model.embed(documents))

        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        total += len(batch)

    logger.info(f"Indexed {total} leaf neurons into ChromaDB.")
    return total


async def index_single_leaf(db: AsyncSession, neuron: Neuron) -> None:
    """Re-index a single leaf neuron after edit."""
    if neuron.node_type != "leaf" or not neuron.is_active:
        return

    collection = get_collection()
    model = get_embedding_model()
    document = _build_document(neuron)
    embeddings = list(model.embed([document]))

    collection.upsert(
        ids=[neuron.id],
        documents=[document],
        embeddings=embeddings,
        metadatas=[{
            "neuron_id": neuron.id,
            "skill_origin": neuron.skill_origin or "",
            "label": neuron.label,
            "layer": neuron.layer,
            "parent_id": neuron.parent_id or "",
        }],
    )


def remove_neuron(neuron_id: str) -> None:
    """Delete a neuron from ChromaDB after pruning."""
    try:
        collection = get_collection()
        collection.delete(ids=[neuron_id])
    except Exception as e:
        logger.warning(f"Failed to remove neuron {neuron_id} from ChromaDB: {e}")


def query_similar_leaves(
    message: str,
    skill_keys: list[str] | None = None,
    top_k: int | None = None,
    threshold: float | None = None,
) -> list[dict]:
    """Embed query, search ChromaDB, filter by threshold, return top-k hits.

    Returns list of dicts with keys: neuron_id, distance, similarity, label, skill_origin.
    """
    if top_k is None:
        top_k = settings.rag_top_k
    if threshold is None:
        threshold = settings.rag_similarity_threshold

    collection = get_collection()
    if collection.count() == 0:
        return []

    model = get_embedding_model()
    query_embedding = list(model.embed([message]))[0]

    # Build where filter for skill_origin if provided
    where = None
    if skill_keys and len(skill_keys) == 1:
        where = {"skill_origin": skill_keys[0]}
    elif skill_keys and len(skill_keys) > 1:
        where = {"skill_origin": {"$in": skill_keys}}

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k * 2, collection.count()),  # over-fetch for threshold filtering
        where=where,
        include=["metadatas", "distances"],
    )

    hits = []
    if results and results["ids"] and results["ids"][0]:
        for idx, doc_id in enumerate(results["ids"][0]):
            distance = results["distances"][0][idx]
            # ChromaDB cosine distance: 0 = identical, 2 = opposite
            # Convert to similarity: 1 - (distance / 2)
            similarity = 1.0 - (distance / 2.0)
            if similarity < threshold:
                continue
            metadata = results["metadatas"][0][idx]
            hits.append({
                "neuron_id": doc_id,
                "distance": distance,
                "similarity": similarity,
                "label": metadata.get("label", ""),
                "skill_origin": metadata.get("skill_origin", ""),
            })

    # Sort by similarity descending, take top_k
    hits.sort(key=lambda h: h["similarity"], reverse=True)
    return hits[:top_k]


async def select_neurons_via_rag(
    db: AsyncSession,
    role_key: str,
    message: str,
    skill_keys: list[str],
    max_neurons: int = 15,
) -> list[Neuron]:
    """Pure RAG selection — vector similarity only, no learning signal.

    Uses vector similarity instead of keyword + activation scoring.
    Returns Neuron ORM objects in RAG ranking order.
    """
    hits = query_similar_leaves(
        message,
        skill_keys=skill_keys,
        top_k=max_neurons,
    )
    if not hits:
        return []

    # Fetch matching Neuron ORM objects
    hit_ids = [h["neuron_id"] for h in hits]
    result = await db.execute(
        select(Neuron).where(
            Neuron.id.in_(hit_ids),
            Neuron.is_active == True,  # noqa: E712
        )
    )
    neuron_map = {n.id: n for n in result.scalars().all()}

    # Preserve RAG ranking order
    ordered = [neuron_map[nid] for nid in hit_ids if nid in neuron_map]
    return ordered


async def select_neurons_hybrid(
    db: AsyncSession,
    role_key: str,
    message: str,
    skill_keys: list[str],
    max_neurons: int = 15,
) -> list[Neuron]:
    """Hybrid selection — RAG for retrieval, neuron scoring for ranking.

    1. RAG over-fetches candidates (2x max_neurons) by semantic similarity
    2. Each candidate gets a combined score:
       combined = 0.5 * rag_similarity + 0.3 * activation_score + 0.2 * keyword_relevance
    3. Top-k by combined score are returned

    This gives semantic understanding on day one (RAG) while allowing the
    activation/feedback loop to increasingly personalize results over time.
    """
    from app.services.neuron_service import (
        compute_activation_score,
        keyword_relevance,
        get_global_token_counter,
    )
    from sqlalchemy.orm import selectinload

    # Over-fetch from RAG to give activation scoring room to re-rank
    hits = query_similar_leaves(
        message,
        skill_keys=skill_keys,
        top_k=max_neurons * 2,
        threshold=settings.rag_similarity_threshold * 0.8,  # slightly looser threshold
    )
    if not hits:
        return []

    # Fetch Neuron ORM objects with firing history for activation scoring
    hit_ids = [h["neuron_id"] for h in hits]
    result = await db.execute(
        select(Neuron).where(
            Neuron.id.in_(hit_ids),
            Neuron.is_active == True,  # noqa: E712
        ).options(selectinload(Neuron.firings))
    )
    neuron_map = {n.id: n for n in result.scalars().all()}

    # Build similarity lookup from RAG hits
    similarity_map = {h["neuron_id"]: h["similarity"] for h in hits}

    global_counter = await get_global_token_counter(db)

    # Score each candidate with combined metric
    scored: list[tuple[float, Neuron]] = []
    for nid, neuron in neuron_map.items():
        rag_sim = similarity_map.get(nid, 0.0)
        activation = compute_activation_score(neuron, neuron.firings, global_counter)
        kw_score = keyword_relevance(message, neuron.label, neuron.summary)

        combined = 0.5 * rag_sim + 0.3 * activation + 0.2 * kw_score
        scored.append((combined, neuron))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [n for _, n in scored[:max_neurons]]


def get_rag_stats() -> dict:
    """Return basic stats about the RAG index."""
    try:
        collection = get_collection()
        return {"indexed_documents": collection.count()}
    except Exception:
        return {"indexed_documents": 0}


def is_indexed() -> bool:
    """Check if the RAG collection has any documents."""
    try:
        collection = get_collection()
        return collection.count() > 0
    except Exception:
        return False
