"""Claude CLI subprocess runner with PTY-based streaming.

Handles the mechanics of spawning claude CLI processes, reading
stream-json output via PTY, and broadcasting status updates via WebSocket.

Separated from agent_service.py (role CRUD + skills management) for
single-responsibility and testability.
"""
import asyncio
import fcntl
import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path

from app.config import settings
from app.ws_manager import ws_manager

logger = logging.getLogger(__name__)

# Track active subprocesses for cancellation
active_processes: dict[str, asyncio.subprocess.Process] = {}

# Serialize access to the shared CLI session
_session_lock = asyncio.Lock()


@dataclass
class CliResult:
    text: str = ""
    thinking: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_creation_tokens: int = 0


def _tool_use_status(tool_name: str, tool_input: dict) -> str | None:
    """Convert a tool_use block into a human-readable status string."""
    if tool_name == "Read":
        path = tool_input.get("file_path", "")
        short = path.split("/")[-1] if path else ""
        return f"Reading {short}..." if short else "Reading file..."
    elif tool_name == "Edit":
        path = tool_input.get("file_path", "")
        short = path.split("/")[-1] if path else ""
        return f"Editing {short}..." if short else "Editing file..."
    elif tool_name == "Write":
        path = tool_input.get("file_path", "")
        short = path.split("/")[-1] if path else ""
        return f"Writing {short}..." if short else "Writing file..."
    elif tool_name == "Bash":
        cmd = tool_input.get("command", "")
        short = cmd[:60] + "..." if len(cmd) > 60 else cmd
        return f"Running: {short}" if short else "Running command..."
    elif tool_name == "Glob":
        pattern = tool_input.get("pattern", "")
        return f"Searching for {pattern}..." if pattern else "Searching files..."
    elif tool_name == "Grep":
        pattern = tool_input.get("pattern", "")
        return f"Searching for '{pattern}'..." if pattern else "Searching content..."
    elif tool_name == "WebSearch":
        query = tool_input.get("query", "")
        return f"Searching: {query}" if query else "Searching web..."
    elif tool_name == "WebFetch":
        return "Fetching web page..."
    elif tool_name == "Task":
        return "Spawning sub-agent..."
    else:
        return f"Using {tool_name}..."


async def run_claude_cli(
    session_uuid: str,
    role_key: str | None,
    message: str,
    model: str,
    is_first_message: bool,
    max_output_tokens: int = 0,
    project_dir: str | None = None,
    system_prompt: str | None = None,
) -> CliResult:
    """Run claude CLI as a subprocess with streaming status updates.

    Uses the shared session lock to serialize access.

    Args:
        session_uuid: CLI session ID for conversation continuity.
        role_key: Role identifier (used for process tracking and WS broadcasts).
        message: The user message to send.
        model: Model ID (e.g. "claude-opus-4-6").
        is_first_message: True to start a new session, False to resume.
        max_output_tokens: Optional token limit (0 = unlimited).
        project_dir: Optional additional project directory for context.
        system_prompt: Pre-built system prompt (built by agent_service).
    """
    async with _session_lock:
        return await _run_claude_cli_inner(
            session_uuid, role_key, message, model,
            is_first_message, max_output_tokens, project_dir,
            system_prompt,
        )


async def _run_claude_cli_inner(
    session_uuid: str,
    role_key: str | None,
    message: str,
    model: str,
    is_first_message: bool,
    max_output_tokens: int = 0,
    project_dir: str | None = None,
    system_prompt: str | None = None,
) -> CliResult:
    """Inner CLI invocation (must be called under _session_lock)."""
    proc_id = role_key or session_uuid

    cmd = [settings.claude_cli_path]

    if is_first_message:
        cmd.extend(["--session-id", session_uuid])
    else:
        cmd.extend(["--resume", session_uuid])

    cmd.extend([
        "-p", message,
        "--output-format", "stream-json",
        "--verbose",
        "--permission-mode", "bypassPermissions",
        "--model", model,
        "--max-turns", "25",
    ])

    # Apply system prompt if provided
    if system_prompt:
        cmd.extend(["--system-prompt", system_prompt])
    elif max_output_tokens > 0:
        approx_words = int(max_output_tokens * 0.75)
        cmd.extend(["--append-system-prompt",
            f"Keep your response under approximately {max_output_tokens} tokens "
            f"(~{approx_words} words). Be concise and direct."
        ])

    if project_dir:
        cmd.extend(["--add-dir", project_dir])

    # Always run from the Jehuty repo root
    jehuty_root = str(Path(__file__).parent.parent.parent.parent)

    logger.info(f"Running Claude CLI: role={role_key}, model={model}, cwd={jehuty_root}")

    # Use a PTY for stdout so Node.js flushes stream-json output in real time
    master_fd, slave_fd = os.openpty()

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=jehuty_root,
        stdout=slave_fd,
        stderr=asyncio.subprocess.PIPE,
    )
    os.close(slave_fd)
    active_processes[proc_id] = proc

    result_text = ""
    thinking_buf = ""
    last_text_len = 0
    last_thinking_len = 0
    usage_data: dict = {}
    seen_tool_ids: set = set()

    try:
        flags = fcntl.fcntl(master_fd, fcntl.F_GETFL)
        fcntl.fcntl(master_fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)

        buf = b""

        def _process_line(line_str: str):
            """Parse a stream-json line and return a list of (type, data) tuples."""
            nonlocal result_text, thinking_buf, last_text_len, last_thinking_len, usage_data, seen_tool_ids
            try:
                event = json.loads(line_str)
            except json.JSONDecodeError:
                return None

            etype = event.get("type")

            if etype == "assistant":
                results = []
                content = event.get("message", {}).get("content", [])

                # First pass: extract text/thinking deltas
                for block in content:
                    btype = block.get("type")
                    if btype == "thinking":
                        full_thinking = block.get("thinking", "")
                        if len(full_thinking) > last_thinking_len:
                            delta = full_thinking[last_thinking_len:]
                            last_thinking_len = len(full_thinking)
                            thinking_buf = full_thinking
                            results.append(("response_thinking", delta))
                    elif btype == "text":
                        full_text = block.get("text", "")
                        if len(full_text) > last_text_len:
                            delta = full_text[last_text_len:]
                            last_text_len = len(full_text)
                            results.append(("response_chunk", delta))

                # Second pass: extract tool-use status (separate from text deltas)
                for block in content:
                    if block.get("type") == "tool_use":
                        tool_id = block.get("id", "")
                        if tool_id and tool_id in seen_tool_ids:
                            continue
                        if tool_id:
                            seen_tool_ids.add(tool_id)
                        tool_name = block.get("name", "unknown")
                        tool_input = block.get("input", {})
                        status = _tool_use_status(tool_name, tool_input)
                        if status:
                            results.append(("thinking", status))

                return results if results else None

            elif etype == "result":
                result_text = event.get("result", "")
                usage_data = event.get("usage", {})
                if event.get("is_error"):
                    logger.error(f"Claude CLI returned error for {proc_id}: {result_text}")

        async def _read_pty():
            nonlocal buf
            while True:
                await asyncio.sleep(0.1)
                try:
                    chunk = os.read(master_fd, 65536)
                except BlockingIOError:
                    continue
                except OSError:
                    break
                if not chunk:
                    break
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    line_str = line.decode(errors='replace').strip()
                    if not line_str:
                        continue
                    results = _process_line(line_str)
                    if results:
                        for rtype, rdata in results:
                            if rtype == "thinking":
                                await ws_manager.broadcast({
                                    "type": "agent_thinking",
                                    "agent_id": proc_id,
                                    "role_key": role_key,
                                    "status": rdata,
                                })
                            elif rtype == "response_chunk":
                                await ws_manager.broadcast({
                                    "type": "response_chunk",
                                    "agent_id": proc_id,
                                    "role_key": role_key,
                                    "text": rdata,
                                })
                            elif rtype == "response_thinking":
                                await ws_manager.broadcast({
                                    "type": "response_thinking",
                                    "agent_id": proc_id,
                                    "role_key": role_key,
                                    "thinking": rdata,
                                })

        reader_task = asyncio.create_task(_read_pty())
        await proc.wait()
        await asyncio.sleep(0.5)
        reader_task.cancel()
        try:
            await reader_task
        except asyncio.CancelledError:
            pass

        if buf.strip():
            for remaining_line in buf.decode(errors='replace').strip().split("\n"):
                _process_line(remaining_line.strip())

        try:
            os.close(master_fd)
        except OSError:
            pass
        master_fd = -1

        if proc.returncode != 0 and not result_text:
            stderr_data = await proc.stderr.read()
            error_msg = stderr_data.decode().strip() if stderr_data else "Unknown error"
            if not is_first_message and "No conversation found" in error_msg:
                logger.warning(f"Stale session for {proc_id}, retrying as new session")
                return await _run_claude_cli_inner(
                    session_uuid, role_key, message, model,
                    is_first_message=True, max_output_tokens=max_output_tokens,
                    project_dir=project_dir,
                    system_prompt=system_prompt,
                )
            logger.error(f"Claude CLI error for {proc_id}: {error_msg}")
            return CliResult(text=f"Error: {error_msg}")

        return CliResult(
            text=result_text or "No response received.",
            thinking=thinking_buf,
            input_tokens=usage_data.get("input_tokens", 0),
            output_tokens=usage_data.get("output_tokens", 0),
            cache_read_tokens=usage_data.get("cache_read_input_tokens", 0),
            cache_creation_tokens=usage_data.get("cache_creation_input_tokens", 0),
        )

    except Exception as e:
        logger.error(f"Claude CLI exception for {proc_id}: {e}")
        if master_fd >= 0:
            try:
                os.close(master_fd)
            except OSError:
                pass
        return CliResult(text=f"Error: {str(e)}")
    finally:
        active_processes.pop(proc_id, None)
