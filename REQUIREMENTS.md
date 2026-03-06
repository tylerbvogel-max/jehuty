# Jehuty Requirements Document

**Project:** Jehuty — Local AI Ender Interface
**Purpose:** Web-based UI for spawning and monitoring Claude Code Enders without API costs
**Client:** Tyler
**Target Audience:** Single user (Tyler) on local machine
**Tech Stack:** React frontend, Python FastAPI backend, SQLite database

---

## 1. Product Vision & Goals

### Problem Statement
- Terminal-based Claude Code workflow is functional but not intuitive
- Want a web UI to spawn Enders, monitor progress, and chat without leaving browser
- Need to avoid Anthropic API costs by using Claude Code's local execution
- Current OpenClaw is overcomplicated for this use case; Jehuty is a focused replacement

### Goals
1. Provide a local web UI for spawning Claude Code Enders
2. Monitor active Enders in real-time (name, status, start time)
3. Maintain persistent chat history with Enders (10-day TTL, then archive to markdown)
4. Let user select project directory and pass context to Claude Code
5. Retrieve archived chats when needed
6. Foundation for future multi-LLM support

### Non-Goals (Phase 2+)
- Multi-user support
- Remote access
- Integration with OpenClaw
- GPU/resource management
- Advanced scheduling or job queues

---

## 2. Architecture Overview

### System Diagram
```
User Browser (Chrome)
    ↓
React Frontend (localhost:3000)
    ↓ HTTP/WebSocket
Python FastAPI Backend (localhost:8000)
    ↓ spawn process
Claude Code CLI
    ↓
Claude API (or local models)
```

### Key Design Decisions
1. **No OpenClaw:** Jehuty directly spawns Claude Code processes
2. **Process-based:** Backend spawns Claude Code CLI commands and monitors them
3. **Persistent chat:** All conversations stored in SQLite, auto-archived after 10 days
4. **Local-only:** No remote access, no authentication needed
5. **Headless:** UI is web-only (Chrome), no Electron/desktop app yet

---

## 3. Core Requirements

### 3.1 Ender Spawning
**Requirement:** User can spawn a new Claude Code Ender from the UI

**Details:**
- Form input: task description, project directory
- Backend spawns Claude Code CLI process
- Capture process ID, start time, initial task
- Store Ender metadata in database
- Return Ender ID to frontend

**Open Questions:**
- How does Claude Code expose Ender output/state? (stdout? Log files? API?)
- What Claude Code command syntax should Jehuty use? (`claude code --task "..."` ?)
- How long does an Ender typically run?

**Success Criteria:**
- User can enter task and directory → Ender spawns → shows in UI with status "running"

---

### 3.2 Ender Monitoring
**Requirement:** User can see active Enders and their status

**Frontend Display:**
- Ender name (or auto-generated ID)
- Current status: `running`, `idle`, `blocked`, `completed`, `error`
- Start time
- Elapsed time
- Last update timestamp

**Backend Behavior:**
- Poll Claude Code process periodically (every 5 seconds)
- Detect status changes
- Update database
- Send updates to frontend via WebSocket or polling

**Database Schema:**
```
agents:
  - id (uuid)
  - name (string, auto-generated or user-provided)
  - status (enum: running, idle, blocked, completed, error)
  - start_time (timestamp)
  - last_update (timestamp)
  - project_dir (string path)
  - initial_task (text)
  - process_id (int or null)
  - output_log (text, stores captured output)
```

**Open Questions:**
- How to detect Ender status reliably? (Process state? Output parsing? Log monitoring?)
- Should backend poll or listen to process events?
- What determines "blocked" state?

---

### 3.3 Chat Interface
**Requirement:** User can chat with Enders and store conversation history

**Frontend Chat UI:**
- List of Enders with chat bubbles
- Input field to send message to Ender
- Display conversation history
- Timestamps for each message
- Sender indicator (User / Ender)

**Backend Behavior:**
- Accept incoming chat messages
- Route to active Ender (or queue if Ender idle?)
- Store message in database
- Return Ender response to frontend

**Database Schema:**
```
conversations:
  - id (uuid)
  - agent_id (fk: agents)
  - created_at (timestamp)
  - archived_at (timestamp, null until archived)

messages:
  - id (uuid)
  - conversation_id (fk: conversations)
  - sender (enum: user, agent)
  - content (text)
  - timestamp (timestamp)

archived_conversations:
  - id (uuid)
  - original_conversation_id (uuid)
  - markdown_summary (text)
  - archived_at (timestamp)
  - original_created_at (timestamp)
```

**Open Questions:**
- How does Jehuty send chat input to a running Ender? (stdin? New CLI invocation? API?)
- Should chat be per-Ender or global?
- Should multi-turn conversations be supported, or one prompt per Ender?

---

### 3.4 Chat History & Archival
**Requirement:** Conversations auto-archive after 10 days, condensed to markdown

**Behavior:**
- Nightly job (or on-demand) checks for conversations >10 days old
- Generates markdown summary of conversation
- Stores in `archived_conversations` table
- Removes old messages from `messages` table (keep conversation record)
- User can still retrieve archived conversations via UI

**Archive Format (Markdown):**
```markdown
# Conversation: [Ender Name]
**Date:** [Start Date] - [End Date]
**Duration:** [X minutes]

## Summary
[1-2 sentence summary of what was accomplished]

## Key Messages
- **User:** [first message]
- **Ender:** [response]
- **User:** [next message]
- **Ender:** [response]
```

**Backend Logic:**
```python
async def archive_old_conversations():
    # Find conversations created >10 days ago with archived_at = null
    # Generate markdown summary
    # Insert into archived_conversations
    # Delete from messages (keep conversation record)
    # Mark archived_at
```

---

### 3.5 Project Context Management
**Requirement:** User selects project directory; Jehuty reads local files for context

**Frontend:**
- Directory picker (file browser or text input)
- Show selected directory path
- Auto-detect CLAUDE.md, dev-playbook files
- Display relevant context to user

**Backend:**
- Receive project directory path
- Read CLAUDE.md (if exists) for project context
- Read relevant files from dev-playbook (ROLES.md, MANIFEST.md, etc.)
- Store project context in memory or database
- Pass context to Claude Code when spawning Ender

**Open Questions:**
- Should Jehuty modify CLAUDE.md or just read it?
- How much context should be passed to Claude Code? (Just CLAUDE.md? Full dev-playbook?)
- Should context be project-specific or global?

---

## 4. API Endpoints

### Ender Management
```
POST /agents/spawn
  body: { task: string, project_dir: string, agent_name?: string }
  response: { agent_id: uuid, status: string, start_time: timestamp }

GET /agents
  response: { agents: [{ id, name, status, start_time, last_update, elapsed_seconds }] }

GET /agents/{agent_id}
  response: { id, name, status, start_time, last_update, output_log }

POST /agents/{agent_id}/stop
  response: { agent_id, status: "stopped" }
```

### Chat
```
GET /agents/{agent_id}/messages
  query: { limit?: int, offset?: int }
  response: { messages: [{ id, sender, content, timestamp }] }

POST /agents/{agent_id}/messages
  body: { content: string }
  response: { message_id, timestamp, content }

GET /conversations/{conversation_id}/archive
  response: { markdown_summary: string, archived_at: timestamp }
```

### Project Context
```
POST /project/select
  body: { directory: string }
  response: { path: string, claude_md: string?, files: string[] }

GET /project/context
  response: { directory: string, files: object }
```

### Real-Time Updates
```
WebSocket /ws/agents
  Subscribe to Ender status updates
  Message: { agent_id, status, last_update }
```

---

## 5. Frontend Requirements

### Pages/Views

#### 1. Dashboard (Home)
- List of active Enders
- Quick stats: running, idle, completed, errors
- New Ender button (opens form)
- Project directory selector

#### 2. Ender Detail View
- Full chat history
- Ender info panel (status, start time, elapsed)
- Chat input area
- View archived conversations (if archived)

#### 3. Archived Conversations
- List of archived chats with dates
- Markdown viewer for each archive
- Search/filter by date

### UI Components
- Ender card (status badge, name, start time, action buttons)
- Chat bubble (message, sender, timestamp)
- Directory picker (modal or sidebar)
- Real-time status indicator (polling or WebSocket)

### Features
- Auto-refresh Ender list (every 5 seconds or via WebSocket)
- Notification when Ender status changes
- Copy chat messages to clipboard
- Export conversation as markdown
- Responsive design (works on Chrome)

---

## 6. Backend Requirements

### Technology Stack
- **Framework:** FastAPI (Python 3.10+)
- **Database:** SQLite with SQLAlchemy ORM
- **Process Management:** subprocess module (Python stdlib)
- **Real-time:** WebSocket (fastapi.WebSocket or similar)
- **Task Scheduling:** APScheduler for nightly archive job

### Key Modules
```
jehuty/
├── app/
│   ├── main.py              # FastAPI app, router registration
│   ├── config.py            # Settings, env vars
│   ├── database.py          # SQLAlchemy setup
│   ├── models.py            # ORM models (Agent, Message, Conversation, Archive)
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── routers/
│   │   ├── agents.py        # Ender spawning, monitoring
│   │   ├── chat.py          # Messages, conversations
│   │   └── project.py       # Project context
│   ├── services/
│   │   ├── agent_service.py # Spawn, monitor, stop Enders
│   │   ├── chat_service.py  # Message routing, storage
│   │   └── archive_service.py # Conversation archival
│   └── tasks/
│       └── archival.py      # Nightly archive job
├── requirements.txt
├── Dockerfile (optional)
└── .env.example
```

### Claude Code Integration (Research)
**Critical unknowns to research:**
1. How does Claude Code CLI work? What's the command syntax?
2. Where does it output logs? (stdout, file, database?)
3. How to detect when an Ender is "running" vs "idle" vs "blocked"?
4. How to send input/messages to a running Ender?
5. Does Claude Code have a native way to expose Ender state, or do we need to parse output?

**Possible approaches:**
- Option A: Parse stdout/stderr from Claude Code process
- Option B: Monitor Claude Code log files
- Option C: Check process state + timeout detection
- Option D: Claude Code exposes an API (research if this exists)


---

## 7. Database Schema

### Tables

#### agents
```sql
CREATE TABLE agents (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'running', -- enum: running, idle, blocked, completed, error
  start_time TIMESTAMP NOT NULL,
  last_update TIMESTAMP NOT NULL,
  project_dir TEXT NOT NULL,
  initial_task TEXT NOT NULL,
  process_id INTEGER,
  output_log TEXT DEFAULT '',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

#### conversations
```sql
CREATE TABLE conversations (
  id TEXT PRIMARY KEY,
  agent_id TEXT NOT NULL REFERENCES agents(id),
  created_at TIMESTAMP NOT NULL,
  archived_at TIMESTAMP,
  created_by TEXT DEFAULT 'system'
)
```

#### messages
```sql
CREATE TABLE messages (
  id TEXT PRIMARY KEY,
  conversation_id TEXT NOT NULL REFERENCES conversations(id),
  sender TEXT NOT NULL, -- enum: user, agent
  content TEXT NOT NULL,
  timestamp TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

#### archived_conversations
```sql
CREATE TABLE archived_conversations (
  id TEXT PRIMARY KEY,
  original_conversation_id TEXT,
  markdown_summary TEXT NOT NULL,
  archived_at TIMESTAMP NOT NULL,
  original_created_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

#### projects (optional, for context storage)
```sql
CREATE TABLE projects (
  id TEXT PRIMARY KEY,
  directory TEXT NOT NULL,
  selected_at TIMESTAMP,
  context_data TEXT, -- JSON blob with CLAUDE.md, etc.
  updated_at TIMESTAMP
)
```

---

## 8. Deployment & Setup

### Local Development
```bash
# Backend
cd jehuty
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend (separate terminal)
cd jehuty-frontend
npm install
npm start  # starts on localhost:3000
```

### Production (Local Machine)
- Create systemd user service for Python backend
- Use node's `serve` or similar for React frontend
- Both run on startup
- Access via `http://localhost:3000`

---

## 9. MVP Definition

### Must-Have (Phase 1)
1. ✅ Spawn Enders via form (task + project dir)
2. ✅ Display Ender list with name, status, start time
3. ✅ Basic chat interface (send/receive messages)
4. ✅ Persist chat to database
5. ✅ Auto-archive after 10 days (markdown summary)
6. ✅ View archived conversations

### Should-Have (Phase 2)
- [ ] Real-time status updates (WebSocket)
- [ ] Better error handling & display
- [ ] Ender output log viewer
- [ ] Auto-detect CLAUDE.md and pass context
- [ ] Search archived conversations
- [ ] Export chat as markdown

### Nice-to-Have (Phase 3+)
- [ ] File browser for project selection
- [ ] Support multiple concurrent Enders
- [ ] Ender resource monitoring (memory, CPU)
- [ ] Custom themes
- [ ] Multi-LLM support (not just Claude Code)

---

## 10. Key Open Questions / Research Items

1. **Claude Code Integration**
   - [ ] What's the actual Claude Code CLI command to spawn an Ender?
   - [ ] How does Claude Code expose Ender state? (logs? API? process monitoring?)
   - [ ] Can we send input to a running Ender, or is it one-shot?
   - [ ] Does Claude Code have a way to persist conversation state?

2. **Ender State Detection**
   - [ ] How to reliably detect Ender status changes?
   - [ ] What does "blocked" mean in Claude Code context?
   - [ ] How long should we wait before considering an Ender "stuck"?

3. **Chat Routing**
   - [ ] How should Jehuty route user messages to Enders?
   - [ ] Should each Ender have its own conversation, or can multiple Enders share one?
   - [ ] Can Enders respond asynchronously, or are responses synchronous?

4. **Process Management**
   - [ ] Should we use subprocess, multiprocessing, or something else?
   - [ ] How to handle Ender crashes/errors gracefully?
   - [ ] Should we implement process restarts?

5. **Frontend Real-Time Updates**
   - [ ] Should we use WebSocket for live status updates, or is polling acceptable?
   - [ ] How often should frontend poll for updates? (5s, 10s, 30s?)

---

## 11. Success Criteria

### Functional
- [ ] User can spawn Ender from web UI (no terminal needed)
- [ ] Ender status displays in real-time
- [ ] Chat messages persist and display correctly
- [ ] Conversations auto-archive after 10 days as markdown
- [ ] Archived conversations are retrievable
- [ ] Project context is read from local filesystem

### Non-Functional
- [ ] Backend responds to requests in <500ms
- [ ] Frontend feels responsive (no hangs)
- [ ] Database doesn't exceed 100MB for 1 year of chat
- [ ] No API costs incurred (uses Claude Code's existing setup)

### User Experience
- [ ] User never needs terminal to interact with Enders
- [ ] Visual feedback for Ender status changes
- [ ] Chat interface is intuitive and responsive
- [ ] Error messages are clear and actionable

---

## 12. Future Considerations (Phase 2+)

### Multi-LLM Support
- Extend architecture to support:
  - Anthropic Claude (via API)
  - Google Gemini
  - Groq
  - Open-source models (Llama, Mistral, etc.)
- Add model selection to Ender spawn form
- Route to appropriate backend based on model choice

### Advanced Features
- [ ] Ender collaboration (multiple Enders working on same task)
- [ ] Workflow/pipeline definitions
- [ ] Integration with git repos (auto-commit changes)
- [ ] Custom system prompts per Ender
- [ ] Conversation branching (explore alternative paths)

---

## 13. Glossary

- **Ender:** An instance of Claude Code running a task
- **Conversation:** A chat history between user and an Ender
- **Archive:** Condensed markdown summary of a conversation (10+ days old)
- **Project Context:** CLAUDE.md, dev-playbook, and other local files that inform the Ender
- **Status:** Ender state (running, idle, blocked, completed, error)

---

## Appendix: Tech Stack Rationale

| Layer | Choice | Why |
|-------|--------|-----|
| Frontend | React | Tyler knows it, good for interactive UIs |
| Backend | FastAPI + Python | Fast, async, perfect for process monitoring |
| Database | SQLite | Local, zero setup, sufficient for single-user |
| Process Mgmt | Python subprocess | Standard, simple, no external dependencies |
| Real-Time | WebSocket | Better than polling for Ender updates |
| Scheduling | APScheduler | Lightweight, good for periodic tasks like archival |

---

**Document Owner:** Tyler
**Last Updated:** Feb 24, 2026
**Status:** Ready for Implementation (Opus)
