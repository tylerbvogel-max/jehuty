"""Benchmark service — compare retrieval strategies across contestants.

Three contestants:
  bare_opus:   Opus with just role identity, no skills
  legacy_opus: Opus with full flat SKILL.md files
  rag_haiku:   Haiku with vector RAG retrieval

Each test case runs in a fresh CLI session (no conversation bleed).
Judging is done by Haiku via CLI subprocess.
"""
import asyncio
import json
import logging
import os
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import yaml
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import BenchmarkRun, BenchmarkResult
from app.services.cli_runner import CliResult

logger = logging.getLogger(__name__)

BENCHMARKS_DIR = Path(__file__).parent.parent.parent / "benchmarks"

# Contestant definitions
CONTESTANTS = {
    "bare_opus": {
        "model": "claude-opus-4-6",
        "retrieval_mode": None,  # no skills at all
        "description": "Opus with just role identity, no skills",
    },
    "legacy_opus": {
        "model": "claude-opus-4-6",
        "retrieval_mode": "legacy",
        "description": "Opus with full flat SKILL.md files",
    },
    "rag_haiku": {
        "model": "claude-haiku-4-5",
        "retrieval_mode": "rag",
        "description": "Haiku with pure vector RAG retrieval",
    },
    "hybrid_haiku": {
        "model": "claude-haiku-4-5",
        "retrieval_mode": "hybrid",
        "description": "Haiku with hybrid RAG + neuron activation scoring",
    },
}

JUDGE_PROMPT = """You are a benchmark judge evaluating AI assistant responses.

Given a prompt, a response, and scoring rubrics, provide scores from 0-10 for three dimensions:
- quality: Technical correctness and depth
- relevance: How well the response addresses the specific question asked
- completeness: Coverage of all aspects the rubric expects

Also provide brief reasoning for each score.

Output ONLY valid JSON with this exact structure:
{
  "quality": <0-10>,
  "relevance": <0-10>,
  "completeness": <0-10>,
  "reasoning": "Brief explanation of scores"
}

PROMPT:
%s

RESPONSE:
%s

RUBRIC:
Quality: %s
Relevance: %s
Completeness: %s

Output the JSON:"""


def list_suites() -> list[str]:
    """List available benchmark suite YAML files."""
    if not BENCHMARKS_DIR.exists():
        return []
    return sorted([f.stem for f in BENCHMARKS_DIR.glob("*.yaml")])


def load_suite(name: str) -> dict:
    """Load a benchmark suite YAML file."""
    path = BENCHMARKS_DIR / f"{name}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Suite not found: {name}")
    return yaml.safe_load(path.read_text())


async def _build_contestant_prompt(
    contestant_key: str,
    role_key: str,
    message: str,
    db: AsyncSession,
) -> str | None:
    """Build the system prompt for a contestant based on their retrieval strategy."""
    from app.services.agent_service import _build_system_prompt_legacy, ROLE_SKILLS
    from app.roles import ROLE_DISPLAY, ROLE_NAMES

    contestant = CONTESTANTS[contestant_key]
    retrieval = contestant["retrieval_mode"]

    if retrieval is None:
        # bare_opus: just role identity
        role_label = ROLE_DISPLAY.get(role_key, role_key)
        frame_name = ROLE_NAMES.get(role_key, role_key)
        return f"You are {frame_name}, the {role_label} in the Jehuty multi-agent system."

    elif retrieval == "legacy":
        return _build_system_prompt_legacy(role_key)

    elif retrieval == "rag":
        from app.services import rag_service, neuron_service
        skill_keys = ROLE_SKILLS.get(role_key, [role_key])
        neurons = await rag_service.select_neurons_via_rag(
            db, role_key, message, skill_keys,
        )
        if neurons:
            return await neuron_service.compose_neuron_prompt(
                db, neurons, role_key,
            )
        # Fall back to legacy if RAG has no results
        return _build_system_prompt_legacy(role_key)

    elif retrieval == "hybrid":
        from app.services import rag_service, neuron_service
        skill_keys = ROLE_SKILLS.get(role_key, [role_key])
        neurons = await rag_service.select_neurons_hybrid(
            db, role_key, message, skill_keys,
        )
        if neurons:
            return await neuron_service.compose_neuron_prompt(
                db, neurons, role_key,
            )
        return _build_system_prompt_legacy(role_key)

    return None


async def _run_cli_fresh(
    message: str,
    model: str,
    system_prompt: str | None,
) -> CliResult:
    """Run a single CLI call with a fresh session (no session reuse)."""
    cmd = [
        settings.claude_cli_path,
        "-p", message,
        "--output-format", "json",
        "--model", model,
        "--max-turns", "1",
        "--permission-mode", "plan",
    ]
    if system_prompt:
        cmd.extend(["--system-prompt", system_prompt])

    jehuty_root = str(Path(__file__).parent.parent.parent.parent)

    # Clean env to avoid CLI nesting issues
    clean_env = {k: v for k, v in os.environ.items()
                 if not k.startswith("CLAUDE_") and k != "CLAUDECODE"}

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=jehuty_root,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=clean_env,
    )
    stdout, stderr = await proc.communicate()

    result = CliResult()
    if proc.returncode != 0:
        result.text = f"CLI error (exit {proc.returncode}): {stderr.decode()[:500]}"
        return result

    try:
        cli_output = json.loads(stdout.decode())
        result.text = cli_output.get("result", "").strip()
        # Extract token usage from CLI JSON output
        usage = cli_output.get("usage", {})
        result.input_tokens = usage.get("input_tokens", 0)
        result.output_tokens = usage.get("output_tokens", 0)
        result.cache_read_tokens = usage.get("cache_read_tokens", 0)
    except (json.JSONDecodeError, KeyError):
        result.text = stdout.decode().strip()

    return result


async def _run_single_test(
    db: AsyncSession,
    run_id: str,
    test_case: dict,
    contestant_key: str,
) -> BenchmarkResult:
    """Run a single test case for one contestant. Fresh CLI session per test."""
    contestant = CONTESTANTS[contestant_key]
    prompt = test_case["prompt"]
    role_key = test_case.get("role", "engineer")

    # Build system prompt
    system_prompt = await _build_contestant_prompt(
        contestant_key, role_key, prompt, db,
    )

    # Time the response
    start = time.monotonic()
    cli_result = await _run_cli_fresh(prompt, contestant["model"], system_prompt)
    elapsed_ms = int((time.monotonic() - start) * 1000)

    result = BenchmarkResult(
        run_id=run_id,
        test_case_id=test_case["id"],
        contestant=contestant_key,
        prompt=prompt,
        response=cli_result.text,
        system_prompt_used=system_prompt[:5000] if system_prompt else None,
        input_tokens=cli_result.input_tokens,
        output_tokens=cli_result.output_tokens,
        cache_read_tokens=cli_result.cache_read_tokens,
        response_time_ms=elapsed_ms,
    )
    db.add(result)
    await db.flush()

    logger.info(
        f"  [{contestant_key}] {test_case['id']}: "
        f"{elapsed_ms}ms, {cli_result.input_tokens}+{cli_result.output_tokens} tokens"
    )
    return result


async def _judge_result(
    result: BenchmarkResult,
    test_case: dict,
) -> None:
    """Judge a benchmark result using Haiku via CLI subprocess."""
    rubric = test_case.get("rubric", {})
    judge_input = JUDGE_PROMPT % (
        result.prompt,
        result.response or "(no response)",
        rubric.get("quality", "Evaluate technical correctness"),
        rubric.get("relevance", "Evaluate relevance to the question"),
        rubric.get("completeness", "Evaluate coverage and completeness"),
    )

    cmd = [
        settings.claude_cli_path,
        "-p", judge_input,
        "--output-format", "json",
        "--model", "claude-haiku-4-5",
        "--max-turns", "1",
        "--permission-mode", "plan",
        "--system-prompt", "You are a benchmark judge. Output only valid JSON. No markdown, no commentary.",
    ]
    jehuty_root = str(Path(__file__).parent.parent.parent.parent)
    clean_env = {k: v for k, v in os.environ.items()
                 if not k.startswith("CLAUDE_") and k != "CLAUDECODE"}

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=jehuty_root,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=clean_env,
    )
    stdout, stderr = await proc.communicate()

    if proc.returncode != 0:
        logger.error(f"Judge CLI failed: {stderr.decode()[:300]}")
        result.judge_reasoning = f"Judge error: {stderr.decode()[:500]}"
        return

    try:
        cli_output = json.loads(stdout.decode())
        response_text = cli_output.get("result", "").strip()
    except (json.JSONDecodeError, KeyError):
        response_text = stdout.decode().strip()

    # Extract JSON from potential code fences
    if "```" in response_text:
        parts = response_text.split("```")
        for part in parts:
            stripped = part.strip()
            if stripped.startswith("json"):
                stripped = stripped[4:].strip()
            if stripped.startswith("{"):
                response_text = stripped
                break

    try:
        scores = json.loads(response_text)
        result.quality_score = float(scores.get("quality", 0))
        result.relevance_score = float(scores.get("relevance", 0))
        result.completeness_score = float(scores.get("completeness", 0))
        result.judge_reasoning = scores.get("reasoning", "")
    except (json.JSONDecodeError, ValueError, TypeError) as e:
        logger.error(f"Failed to parse judge scores: {e}")
        result.judge_reasoning = f"Parse error: {response_text[:500]}"


async def run_benchmark(
    db: AsyncSession,
    suite_name: str,
    contestants: list[str] | None = None,
    test_ids: list[str] | None = None,
) -> BenchmarkRun:
    """Orchestrate a full benchmark run.

    Iterates test cases x contestants, runs each, judges each, commits results.
    """
    suite = load_suite(suite_name)
    test_cases = suite.get("test_cases", [])

    # Filter by test_ids if specified
    if test_ids:
        test_cases = [tc for tc in test_cases if tc["id"] in test_ids]

    # Default to all contestants
    if not contestants:
        contestants = list(CONTESTANTS.keys())

    # Create run record
    run = BenchmarkRun(
        name=f"{suite_name} ({len(test_cases)} tests x {len(contestants)} contestants)",
        status="running",
        suite_file=suite_name,
    )
    db.add(run)
    await db.flush()

    logger.info(f"Starting benchmark run {run.id}: {run.name}")

    try:
        for test_case in test_cases:
            for contestant_key in contestants:
                logger.info(f"Running: {test_case['id']} / {contestant_key}")
                result = await _run_single_test(db, run.id, test_case, contestant_key)

                # Judge the result
                logger.info(f"Judging: {test_case['id']} / {contestant_key}")
                await _judge_result(result, test_case)
                await db.flush()

        run.status = "complete"
        run.completed_at = datetime.now(timezone.utc)
        await db.commit()
        logger.info(f"Benchmark run {run.id} complete.")

    except Exception as e:
        logger.error(f"Benchmark run failed: {e}")
        run.status = "failed"
        await db.commit()
        raise

    return run


def get_comparison(results: list[BenchmarkResult]) -> dict:
    """Aggregate scores by contestant for comparison.

    Returns dict keyed by contestant with avg scores and total tokens.
    """
    from collections import defaultdict

    stats: dict[str, dict] = defaultdict(lambda: {
        "count": 0,
        "quality_sum": 0.0,
        "relevance_sum": 0.0,
        "completeness_sum": 0.0,
        "total_input_tokens": 0,
        "total_output_tokens": 0,
        "total_cache_read_tokens": 0,
        "total_response_time_ms": 0,
    })

    for r in results:
        s = stats[r.contestant]
        s["count"] += 1
        if r.quality_score is not None:
            s["quality_sum"] += r.quality_score
        if r.relevance_score is not None:
            s["relevance_sum"] += r.relevance_score
        if r.completeness_score is not None:
            s["completeness_sum"] += r.completeness_score
        s["total_input_tokens"] += r.input_tokens
        s["total_output_tokens"] += r.output_tokens
        s["total_cache_read_tokens"] += r.cache_read_tokens
        s["total_response_time_ms"] += r.response_time_ms

    comparison = {}
    for contestant, s in stats.items():
        n = max(s["count"], 1)
        comparison[contestant] = {
            "test_count": s["count"],
            "avg_quality": round(s["quality_sum"] / n, 2),
            "avg_relevance": round(s["relevance_sum"] / n, 2),
            "avg_completeness": round(s["completeness_sum"] / n, 2),
            "avg_overall": round(
                (s["quality_sum"] + s["relevance_sum"] + s["completeness_sum"]) / (n * 3), 2
            ),
            "total_input_tokens": s["total_input_tokens"],
            "total_output_tokens": s["total_output_tokens"],
            "total_cache_read_tokens": s["total_cache_read_tokens"],
            "total_response_time_ms": s["total_response_time_ms"],
            "description": CONTESTANTS.get(contestant, {}).get("description", ""),
        }

    return comparison
