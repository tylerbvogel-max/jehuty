#!/usr/bin/env python3
"""Standalone script to decompose all skills into neurons.

Run from backend/ with: python scripts/decompose_all.py

Phase 1: Calls Claude CLI per skill, saves JSON results to scripts/neurons_cache/
Phase 2: Loads cached JSON into the database (retries if DB is locked)
"""
import asyncio
import json
import logging
import os
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

JEHUTY_ROOT = str(Path(__file__).parent.parent.parent)
SKILLS_DIR = Path(JEHUTY_ROOT) / ".claude" / "skills"
CACHE_DIR = Path(__file__).parent / "neurons_cache"
DB_PATH = str(Path(__file__).parent.parent / "jehuty.db")

DECOMPOSE_PROMPT = """Decompose the following skill document into a hierarchical JSON structure.

The hierarchy should be:
- **domain**: A single top-level domain name for this skill area
- **skillsets**: 3-6 logical groupings of related capabilities
  - Each skillset has **tasks**: 2-4 concrete task categories
    - Each task has either **leaves** (atomic heuristics) or **subtasks** for deeper nesting
    - Nesting via subtasks is allowed up to 6 levels total
    - Terminal nodes are always **leaves**: 2-4 atomic, actionable heuristics (200-500 tokens each)

Use "subtasks" when a task is too broad for direct leaf decomposition. Each subtask follows
the same structure as a task (label, summary, and either leaves or further subtasks).

Each leaf should be a self-contained instruction that an AI agent can apply directly.
Include a 1-sentence summary for each skillset and task.

Output ONLY valid JSON with this exact structure:
{
  "domain": "Domain Name",
  "skillsets": [
    {
      "label": "Skillset Name",
      "summary": "One sentence description",
      "tasks": [
        {
          "label": "Task Name",
          "summary": "One sentence description",
          "leaves": [
            {
              "label": "Leaf heuristic title",
              "content": "200-500 token actionable heuristic with examples...",
              "summary": "One sentence description"
            }
          ]
        }
      ]
    }
  ]
}

SKILL DOCUMENT TO DECOMPOSE:

%s"""


def load_skill_content(skill_key: str) -> str | None:
    skill_file = SKILLS_DIR / skill_key / "SKILL.md"
    if not skill_file.exists():
        return None
    content = skill_file.read_text()
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            return parts[2].strip()
    return content.strip()


def get_available_skills() -> list[str]:
    if not SKILLS_DIR.exists():
        return []
    return sorted([
        d.name for d in SKILLS_DIR.iterdir()
        if d.is_dir() and (d / "SKILL.md").exists()
    ])


async def decompose_via_cli(skill_key: str, content: str) -> dict | None:
    from app.config import settings

    prompt = DECOMPOSE_PROMPT % content
    cmd = [
        settings.claude_cli_path,
        "-p", prompt,
        "--output-format", "json",
        "--model", "claude-haiku-4-5",
        "--max-turns", "1",
        "--permission-mode", "bypassPermissions",
        "--system-prompt", "You are a technical analyst. Output only valid JSON. No markdown, no commentary.",
    ]
    clean_env = {k: v for k, v in os.environ.items()
                 if not k.startswith("CLAUDE_") and k != "CLAUDECODE"}

    proc = await asyncio.create_subprocess_exec(
        *cmd, cwd=JEHUTY_ROOT,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
        env=clean_env,
    )
    stdout, stderr = await proc.communicate()

    if proc.returncode != 0:
        logger.error(f"  CLI failed: {stderr.decode()[:300]}")
        return None

    try:
        cli_output = json.loads(stdout.decode())
        response_text = cli_output.get("result", "").strip()
    except (json.JSONDecodeError, KeyError):
        response_text = stdout.decode().strip()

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
        return json.loads(response_text)
    except json.JSONDecodeError as e:
        logger.error(f"  JSON parse failed: {e}")
        return None


def _insert_task_recursive(
    conn: sqlite3.Connection,
    parent_id: str,
    layer: int,
    task_data: dict,
    skill_key: str,
    now: str,
    max_depth: int = 6,
) -> int:
    """Recursively insert a task node and its children (subtasks or leaves).

    If the task has "subtasks", recurse into each. Otherwise insert "leaves"
    as terminal leaf nodes. Max depth prevents runaway nesting.
    """
    created = 0
    task_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO neurons (id, parent_id, layer, node_type, label, content, summary, skill_origin, invocations, avg_utility, is_active, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (task_id, parent_id, layer, "task", task_data["label"], None, task_data.get("summary"), skill_key, 0, 0.5, 1, now, now)
    )
    created += 1

    # Recurse into subtasks if present and depth allows
    if "subtasks" in task_data and layer < max_depth - 1:
        for sub in task_data["subtasks"]:
            created += _insert_task_recursive(conn, task_id, layer + 1, sub, skill_key, now, max_depth)
    else:
        # Terminal: insert leaves
        for leaf_data in task_data.get("leaves", []):
            leaf_id = str(uuid.uuid4())
            conn.execute(
                "INSERT INTO neurons (id, parent_id, layer, node_type, label, content, summary, skill_origin, invocations, avg_utility, is_active, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (leaf_id, task_id, layer + 1, "leaf", leaf_data["label"], leaf_data.get("content"), leaf_data.get("summary"), skill_key, 0, 0.5, 1, now, now)
            )
            created += 1

    return created


def insert_neuron_tree(conn: sqlite3.Connection, skill_key: str, data: dict) -> int:
    now = datetime.now(timezone.utc).isoformat()
    created = 0

    domain_label = data.get("domain", skill_key)
    domain_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO neurons (id, parent_id, layer, node_type, label, content, summary, skill_origin, invocations, avg_utility, is_active, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (domain_id, None, 0, "domain", domain_label, None, f"Domain: {domain_label}", skill_key, 0, 0.5, 1, now, now)
    )
    created += 1

    for ss_data in data.get("skillsets", []):
        ss_id = str(uuid.uuid4())
        conn.execute(
            "INSERT INTO neurons (id, parent_id, layer, node_type, label, content, summary, skill_origin, invocations, avg_utility, is_active, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (ss_id, domain_id, 1, "skillset", ss_data["label"], None, ss_data.get("summary"), skill_key, 0, 0.5, 1, now, now)
        )
        created += 1

        for task_data in ss_data.get("tasks", []):
            created += _insert_task_recursive(conn, ss_id, 2, task_data, skill_key, now)

    conn.commit()
    return created


async def phase1_decompose():
    """Phase 1: Decompose skills via CLI, cache results as JSON."""
    CACHE_DIR.mkdir(exist_ok=True)
    skills = get_available_skills()
    logger.info(f"Phase 1: Decomposing {len(skills)} skills via Claude CLI")

    for skill_key in skills:
        cache_file = CACHE_DIR / f"{skill_key}.json"
        if cache_file.exists():
            logger.info(f"  {skill_key}: cached, skipping CLI call")
            continue

        content = load_skill_content(skill_key)
        if not content:
            logger.info(f"  {skill_key}: no SKILL.md, skipping")
            continue

        logger.info(f"  Decomposing: {skill_key} ({len(content)} chars)...")
        data = await decompose_via_cli(skill_key, content)
        if data:
            cache_file.write_text(json.dumps(data, indent=2))
            ss_count = len(data.get("skillsets", []))
            leaf_count = sum(
                len(leaf)
                for ss in data.get("skillsets", [])
                for t in ss.get("tasks", [])
                for leaf in [t.get("leaves", [])]
            )
            logger.info(f"    -> cached: {ss_count} skillsets, {leaf_count} leaves")
        else:
            logger.error(f"    -> decomposition failed")


def phase2_load():
    """Phase 2: Load cached JSON into database."""
    if not CACHE_DIR.exists():
        logger.error("No cache directory. Run phase 1 first.")
        return

    cache_files = sorted(CACHE_DIR.glob("*.json"))
    logger.info(f"Phase 2: Loading {len(cache_files)} cached decompositions into DB")

    try:
        conn = sqlite3.connect(DB_PATH, timeout=30)
        conn.execute("PRAGMA busy_timeout = 30000")
    except sqlite3.OperationalError as e:
        logger.error(f"Cannot open database: {e}")
        logger.info("Tip: Stop the backend server first, or try again later.")
        return

    total_created = 0
    for cache_file in cache_files:
        skill_key = cache_file.stem
        # Check if already in DB
        existing = conn.execute(
            "SELECT COUNT(*) FROM neurons WHERE skill_origin = ?", (skill_key,)
        ).fetchone()[0]
        if existing > 0:
            logger.info(f"  {skill_key}: already in DB ({existing} neurons), skipping")
            continue

        data = json.loads(cache_file.read_text())
        try:
            count = insert_neuron_tree(conn, skill_key, data)
            total_created += count
            logger.info(f"  {skill_key}: {count} neurons inserted")
        except sqlite3.OperationalError as e:
            logger.error(f"  {skill_key}: DB error: {e}")
            continue

    conn.close()
    logger.info(f"Done! Total neurons inserted: {total_created}")


async def main():
    # Strip Claude env vars
    for key in list(os.environ.keys()):
        if key.startswith("CLAUDE_") or key == "CLAUDECODE":
            del os.environ[key]

    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["1", "2", "both"], default="both",
                        help="1=decompose only, 2=load DB only, both=full pipeline")
    args = parser.parse_args()

    if args.phase in ("1", "both"):
        await phase1_decompose()

    if args.phase in ("2", "both"):
        phase2_load()


if __name__ == "__main__":
    asyncio.run(main())
