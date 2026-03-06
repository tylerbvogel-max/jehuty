#!/usr/bin/env python3
"""Standalone benchmark runner script.

Usage:
    cd backend && source venv/bin/activate
    python scripts/run_benchmark.py v1_baseline
    python scripts/run_benchmark.py v1_baseline --contestants rag_haiku bare_opus
    python scripts/run_benchmark.py v1_baseline --test-ids far-compliance-001 engineer-debug-001
"""
import asyncio
import json
import logging
import os
import sys
from pathlib import Path

# Add backend/ to path
sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)
logger = logging.getLogger(__name__)


async def main():
    # Strip Claude env vars
    for key in list(os.environ.keys()):
        if key.startswith("CLAUDE_") or key == "CLAUDECODE":
            del os.environ[key]

    import argparse
    parser = argparse.ArgumentParser(description="Run a Jehuty benchmark suite")
    parser.add_argument("suite", help="Suite name (e.g. v1_baseline)")
    parser.add_argument("--contestants", nargs="+", default=None,
                        help="Contestants to include (default: all)")
    parser.add_argument("--test-ids", nargs="+", default=None,
                        help="Specific test case IDs to run (default: all)")
    args = parser.parse_args()

    from app.database import init_db, async_session
    from app.services import benchmark_service

    await init_db()
    logger.info(f"Running benchmark suite: {args.suite}")

    async with async_session() as db:
        run = await benchmark_service.run_benchmark(
            db, args.suite,
            contestants=args.contestants,
            test_ids=args.test_ids,
        )

        # Print comparison
        from sqlalchemy.orm import selectinload
        from sqlalchemy import select
        from app.models import BenchmarkRun

        result = await db.execute(
            select(BenchmarkRun)
            .where(BenchmarkRun.id == run.id)
            .options(selectinload(BenchmarkRun.results))
        )
        run = result.scalar_one()
        comparison = benchmark_service.get_comparison(list(run.results))

        print("\n" + "=" * 70)
        print(f"BENCHMARK RESULTS: {run.name}")
        print(f"Status: {run.status}")
        print("=" * 70)

        for contestant, stats in sorted(comparison.items()):
            print(f"\n--- {contestant} ({stats['description']}) ---")
            print(f"  Tests:        {stats['test_count']}")
            print(f"  Avg Quality:  {stats['avg_quality']:.1f}/10")
            print(f"  Avg Relevance:{stats['avg_relevance']:.1f}/10")
            print(f"  Avg Complete: {stats['avg_completeness']:.1f}/10")
            print(f"  Avg Overall:  {stats['avg_overall']:.1f}/10")
            print(f"  Total Tokens: {stats['total_input_tokens']}in + {stats['total_output_tokens']}out")
            print(f"  Total Time:   {stats['total_response_time_ms']}ms")

        print("\n" + "=" * 70)
        print(f"Run ID: {run.id}")
        print(f"View full results: GET /benchmarks/runs/{run.id}")
        print(f"View comparison:   GET /benchmarks/runs/{run.id}/compare")


if __name__ == "__main__":
    asyncio.run(main())
