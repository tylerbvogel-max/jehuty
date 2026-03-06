"""Benchmark API endpoints."""
import asyncio
import logging
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db, async_session
from app.models import BenchmarkRun, BenchmarkResult
from app.services import benchmark_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/benchmarks", tags=["benchmarks"])


@router.get("/suites")
async def list_suites():
    """List available benchmark suite YAML files."""
    return {"suites": benchmark_service.list_suites()}


@router.post("/run/{suite_name}")
async def start_run(
    suite_name: str,
    contestants: list[str] | None = None,
    test_ids: list[str] | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Start a benchmark run as a background task."""
    # Validate suite exists
    available = benchmark_service.list_suites()
    if suite_name not in available:
        raise HTTPException(404, f"Suite not found: {suite_name}. Available: {available}")

    # Run benchmark in background — the service creates its own BenchmarkRun record
    run_id_holder: list[str] = []

    async def _background_run():
        try:
            async with async_session() as bg_db:
                run = await benchmark_service.run_benchmark(
                    bg_db, suite_name,
                    contestants=contestants,
                    test_ids=test_ids,
                )
                run_id_holder.append(run.id)
        except Exception as e:
            logger.error(f"Background benchmark failed: {e}")

    task = asyncio.create_task(_background_run())

    # Give the task a moment to create the run record
    await asyncio.sleep(0.5)

    return {
        "run_id": run_id_holder[0] if run_id_holder else None,
        "status": "running",
        "suite": suite_name,
        "message": "Benchmark started in background. Poll /benchmarks/runs for results.",
    }


@router.get("/runs")
async def list_runs(db: AsyncSession = Depends(get_db)):
    """List all benchmark runs."""
    result = await db.execute(
        select(BenchmarkRun).order_by(BenchmarkRun.created_at.desc())
    )
    runs = result.scalars().all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "status": r.status,
            "suite_file": r.suite_file,
            "created_at": r.created_at,
            "completed_at": r.completed_at,
        }
        for r in runs
    ]


@router.get("/runs/{run_id}")
async def get_run(run_id: str, db: AsyncSession = Depends(get_db)):
    """Get full results for a benchmark run."""
    result = await db.execute(
        select(BenchmarkRun)
        .where(BenchmarkRun.id == run_id)
        .options(selectinload(BenchmarkRun.results))
    )
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(404, "Run not found")

    return {
        "id": run.id,
        "name": run.name,
        "status": run.status,
        "suite_file": run.suite_file,
        "created_at": run.created_at,
        "completed_at": run.completed_at,
        "results": [
            {
                "id": r.id,
                "test_case_id": r.test_case_id,
                "contestant": r.contestant,
                "prompt": r.prompt,
                "response": r.response,
                "input_tokens": r.input_tokens,
                "output_tokens": r.output_tokens,
                "cache_read_tokens": r.cache_read_tokens,
                "quality_score": r.quality_score,
                "relevance_score": r.relevance_score,
                "completeness_score": r.completeness_score,
                "judge_reasoning": r.judge_reasoning,
                "response_time_ms": r.response_time_ms,
                "created_at": r.created_at,
            }
            for r in run.results
        ],
    }


@router.get("/runs/{run_id}/compare")
async def compare_run(run_id: str, db: AsyncSession = Depends(get_db)):
    """Get aggregated comparison scores by contestant."""
    result = await db.execute(
        select(BenchmarkRun)
        .where(BenchmarkRun.id == run_id)
        .options(selectinload(BenchmarkRun.results))
    )
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(404, "Run not found")

    comparison = benchmark_service.get_comparison(list(run.results))
    return {
        "run_id": run.id,
        "name": run.name,
        "status": run.status,
        "comparison": comparison,
    }
