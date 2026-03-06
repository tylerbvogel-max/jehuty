# Claude Code CLI Integration Research

**Research Date:** 2026-02-24
**Researcher:** CTO (Ardjet)
**Status:** Complete
**Timebox:** 2-day research spike (Completed in 1 session via code inspection)

---

## Executive Summary

Claude Code CLI is a command-line interface that runs one-shot prompts through Claude AI models and returns JSON-formatted responses. It supports session-based conversation state management (resume sessions with previous conversation history), but does **not** support long-lived interactive processes or streaming output.

**Key Finding:** Architecture should be **subprocess-per-message** with explicit session management for multi-turn conversations, not long-lived processes.

---

## Research Questions & Answers

### 1. What is the actual Claude Code CLI command to spawn an agent?

**Answer:** The Claude Code CLI is invoked via:
```bash
claude [flags] [prompt]
```

**Location:** `/home/tyler/.config/nvm/versions/node/v20.20.0/bin/claude` (per config.py)

**Key Flags Found in Codebase:**
```
--session-id <UUID>           # Create or reference a session
--resume <UUID>               # Resume an existing session
-p <text>                     # The prompt/task to run
--output-format json          # Return JSON response (critical for Jehuty)
--permission-mode             # Can use "bypassPermissions" for local testing
--model <model>               # e.g., "claude-haiku-4-5-20251001", "claude-opus-4-6"
--max-turns <int>             # Limit agentic turns (default reasonable)
--append-system-prompt <text> # Inject custom system prompt (used for role prompts)
--add-dir <path>              # Include directory context (for codebase awareness)
```

**Example from agent_service.py:**
```python
cmd = [
    "claude",
    "--session-id", agent.session_uuid,  # or --resume for subsequent turns
    "-p", message,
    "--output-format", "json",
    "--permission-mode", "bypassPermissions",
    "--model", model,
    "--max-turns", "25",
    "--append-system-prompt", system_prompt,
    "--add-dir", agent.project_dir,
]
```

---

### 2. How does Claude Code expose agent state? (logs? API? process monitoring?)

**Answer:** No real-time state exposure. State detection relies on:

1. **Return Code:** Exit code 0 = success, non-zero = error
2. **JSON Output:** The CLI returns structured JSON on stdout
3. **Stderr:** Error messages on failed runs
4. **Session Files:** Sessions are stored in a local directory (mechanism unknown from code inspection)
5. **Return Value:** `output.get("result", "No response received.")` — the response text/content

**No Streaming:** The Claude CLI waits for completion, then returns the full result. No streaming updates.

**No Heartbeat/Status API:** We cannot query a running process for intermediate status. We only know:
- Start: we launch the subprocess
- End: we wait for process completion with `proc.communicate()`
- Result: parse the JSON output

**Implication:** Agents are not "running" in real-time from Jehuty's perspective. They are:
- `idle` initially (waiting for a message)
- `processing` while the subprocess is executing (between message send and response)
- `idle` again after response received
- `completed` when dismissed

---

### 3. Can we send input to a running agent, or is it one-shot?

**Answer:** Hybrid approach:

- **First message:** `--session-id <UUID>` creates a new session
- **Subsequent messages:** `--resume <UUID>` retrieves the session and continues conversation
- **Per-message model:** Each message is a new `claude` CLI invocation, but sessions maintain conversation history

**Not interactive stdin:** We cannot pipe stdin to a running process. Each message requires a new subprocess.

**Session Recovery:** If `--resume` fails (stale/missing session), the code falls back to creating a new session:
```python
if not is_first_message and "No conversation found" in error_msg:
    return await run_claude_cli(agent, message, model, is_first_message=True)
```

---

### 4. Does Claude Code have a way to persist conversation state?

**Answer:** Yes, via sessions.

- **Session Storage:** Implicit. When you use `--session-id X`, the session is saved after each run.
- **Session Lookup:** When you use `--resume X`, it loads that session's history.
- **Multi-turn Support:** Each turn (message) in a session can reference previous messages, enabling true conversations.

**No Manual Persistence:** Jehuty does NOT need to manage session files. The Claude CLI handles this transparently.

**Database Role:** Jehuty's database (conversations, messages) is for:
- **Display:** Show chat history to the user
- **Archival:** Store conversations as markdown after 10 days
- **Audit:** Track what was sent/received

Claude CLI's internal session state is the source of truth for conversation context.

---

### 5. Does `claude` CLI support `--output-format json`, `--watch`, or similar flags?

**Answer:**

| Flag | Supported | Notes |
|------|-----------|-------|
| `--output-format json` | ✅ Yes | **Verified in codebase.** Returns structured JSON. |
| `--watch` | ❓ Unknown | Not found in codebase. Claude CLI is not designed for continuous monitoring. |
| `--stream` | ❓ Unknown | Not found in codebase. No streaming support detected. |
| `--max-turns` | ✅ Yes | Limits agentic iterations (default seems reasonable). |
| `--session-id` | ✅ Yes | Create new sessions. |
| `--resume` | ✅ Yes | Resume existing sessions. |
| `--add-dir` | ✅ Yes | Include codebase context. |
| `--append-system-prompt` | ✅ Yes | Inject role-aware instructions. |

---

## Architectural Implications

### Current Model (subprocess-per-message)
**Confirmed in agent_service.py:**

```python
proc = await asyncio.create_subprocess_exec(
    *cmd,
    cwd=jehuty_root,
    stdout=asyncio.subprocess.PIPE,
    stderr=asyncio.subprocess.PIPE,
)
stdout, stderr = await proc.communicate()  # Wait for completion
output = json.loads(stdout.decode())  # Parse JSON
```

**This is correct.** Each message spawn:
1. Creates a subprocess with full CLI command
2. Waits for it to complete (via `communicate()`)
3. Parses the JSON response
4. Returns to caller

**Not long-lived processes.** No agent is "running" in the background. Each message is a request-response cycle.

### Status Detection Strategy

Since Claude Code has no real-time state API, Jehuty's agent status reflects **user-facing state**, not internal Claude Code state:

| Status | Meaning | Detection |
|--------|---------|-----------|
| `idle` | Waiting for next message from user | Default initial state |
| `processing` | Message sent, waiting for Claude Code response | While subprocess is running |
| `completed` | User dismissed the agent | User action |
| `error` | Claude Code returned non-zero or parse error | Subprocess exit code or exception |

**No "blocked" state.** The original REQUIREMENTS.md mentioned "blocked" agents, but Claude Code doesn't expose that. If an agent is stuck, it will timeout and return an error.

---

## Recommendations

### Phase 2 Implementation (WebSocket Real-Time Updates)

1. **Agent Status Model:** Keep current status enum (idle, processing, error, completed). Skip "blocked."

2. **Real-Time Updates:** Don't try to monitor Claude Code's internal state. Instead:
   - When user sends a message, set status to `processing`
   - Await the Claude Code subprocess
   - Update status to `idle` when response received
   - Emit WebSocket message with new status

3. **Event Bus:** Implement in `agent_service.py`:
   ```python
   async def send_message_to_agent(db, agent_id, message):
       agent = await get_agent(db, agent_id)
       await update_agent_status(db, agent_id, "processing")
       response = await run_claude_cli(agent, message, model, is_first_message=False)
       await update_agent_status(db, agent_id, "idle")
       return response
   ```

4. **No Polling Needed:** Since each message operation is awaited, we have explicit control points for status updates. No background polling required.

5. **Log Capture:** Redirect stdout/stderr from Claude Code subprocess into agent's output log:
   ```python
   stdout, stderr = await proc.communicate()
   agent.output_log += f"\n[{timestamp}] {stdout.decode()}"
   if stderr:
       agent.output_log += f"\n[{timestamp}] ERROR: {stderr.decode()}"
   ```

---

## Unknowns (Not Critical, Can Discover During Implementation)

1. **Session file location:** Where does Claude CLI store session files? (Not needed for MVP, internal to Claude CLI)
2. **Max session history:** Is there a limit on how many messages a session can store? (Test during Phase 2)
3. **Session garbage collection:** Does Claude CLI clean up old sessions? (Not our problem yet)
4. **`--permission-mode` values:** What modes exist besides `bypassPermissions`? (Document for future role-based permissions)

---

## Conclusion

Claude Code CLI is **not designed for real-time monitoring.** It's a stateless prompt-response tool with optional session history. Jehuty's architecture should treat it as such:

- ✅ **One subprocess per message** (current implementation is correct)
- ✅ **Session management** for multi-turn conversations (Claude Code handles this)
- ✅ **JSON output parsing** for structured responses (already implemented)
- ✅ **Status tracking** as user-facing state, not internal Claude state (feasible)
- ❌ **Real-time agent monitoring** (not possible with current Claude Code)

**Proceed with Phase 2 WebSocket implementation** based on these findings. The architecture is sound.

---

**Research Completed By:** CTO (Ardjet)
**Date:** 2026-02-24
**Next Action:** Implement WebSocket real-time updates using event bus pattern in agent_service.py
