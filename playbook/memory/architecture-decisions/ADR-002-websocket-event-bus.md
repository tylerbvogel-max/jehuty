# ADR-002: WebSocket Event Bus for Real-Time Ender Status Updates

**Status:** Accepted
**Date:** 2026-02-24
**Owner:** CTO (Ardjet)
**Related Issue:** REQUIREMENTS.md §3.2 (Ender Monitoring)
**Relates to:** playbook/DECISION_LOG.md (2026-02-24)

---

## Context

**Problem:** Jehuty displays Ender status (running, idle, blocked, completed, error) to the user. Currently this is polled (frontend requests status every 5 seconds). Polling is:
- Inefficient (unnecessary requests if status hasn't changed)
- Latent (up to 5-second delay before user sees update)
- Not scalable (10 concurrent Enders = 2 requests/sec, 600 requests/hour per client)

**Goal:** Deliver real-time status updates with <1 second latency and minimal resource usage.

**Constraints:**
- Claude Code CLI has no native state API — we can only infer state from process monitoring
- Single-user, local-only app — no need for multi-user coordination
- Phase 2 timeline: must implement in 2-3 weeks

---

## Decision

Implement a **WebSocket Event Bus** pattern:

1. **Backend (agent_service.py):**
   - Spawn Enders as normal via subprocess
   - Monitor Ender process status (running, idle, blocked, completed, error)
   - When status changes, **emit event** to event bus
   - Event bus **broadcasts** to all connected WebSocket clients

2. **Frontend (Dashboard.tsx):**
   - On mount, establish WebSocket connection to `/ws/agents`
   - Listen for status change events
   - Update local state when event received
   - Display updated status immediately

3. **Event Bus Implementation:**
   - `asyncio.Queue` for buffering events
   - One listener per WebSocket client
   - Graceful disconnection cleanup

---

## Architecture Diagram

```
Ender Process Monitor          Event Bus          WebSocket Clients
┌──────────────────┐      ┌─────────────┐      ┌─────────────────┐
│ agent_service.py │──→   │event_bus.py │──→   │ Frontend (React) │
│                  │      │             │      │                 │
│ - spawn()        │      │ - emit()    │      │ - Listen for    │
│ - monitor()      │      │ - subscribe │      │   status events │
│ - on_status_     │      │             │      │ - Update UI     │
│   change()       │      └─────────────┘      └─────────────────┘
└──────────────────┘
                         WebSocket /ws/agents
```

---

## Alternatives Considered

### 1. Polling (Status Quo)
**Pros:**
- Simple, no infrastructure needed
- Works with all browsers
- No connection management

**Cons:**
- High latency (up to poll interval)
- Inefficient (many empty polls)
- Not scalable to 10+ Enders

**Decision:** Rejected — doesn't meet real-time requirement

---

### 2. Server-Sent Events (SSE)
**Pros:**
- Simpler than WebSocket (HTTP-based)
- Automatic reconnection
- Works with load balancers

**Cons:**
- Unidirectional (server → client only)
- Not bidirectional (can't send commands yet, but may need later for Ender control)
- Less widely supported in older browsers

**Decision:** Rejected — might need bidirectional later (Phase 3 Ender control)

---

### 3. WebSocket (Our Choice)
**Pros:**
- Bidirectional (future-proof for phase 3)
- Low latency
- Handles high-frequency updates efficiently
- Industry standard for real-time apps

**Cons:**
- More complex than polling/SSE
- Connection management (reconnects, cleanup)
- Requires connection pooling

**Decision:** Chosen — best tradeoff of simplicity, scalability, and future extensibility

---

## Implementation Details

### Backend (FastAPI)

```python
# app/services/event_bus.py
class AgentEventBus:
    def __init__(self):
        self._subscribers = {}  # {client_id: asyncio.Queue}

    async def subscribe(self, client_id: str) -> asyncio.Queue:
        """Subscribe to Ender status events"""
        queue = asyncio.Queue()
        self._subscribers[client_id] = queue
        return queue

    async def unsubscribe(self, client_id: str):
        """Unsubscribe from events"""
        self._subscribers.pop(client_id, None)

    async def emit(self, event: dict):
        """Emit status change event to all subscribers"""
        for queue in self._subscribers.values():
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                # Drop event if queue is full (client slow)
                pass

# app/routers/agents.py (WebSocket endpoint)
@router.websocket("/ws/agents")
async def websocket_agents(websocket: WebSocket):
    await websocket.accept()
    client_id = str(uuid4())
    queue = await event_bus.subscribe(client_id)

    try:
        while True:
            event = await queue.get()
            await websocket.send_json(event)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        await event_bus.unsubscribe(client_id)

# app/services/agent_service.py (emit on status change)
async def monitor_agent(agent_id: str):
    """Monitor Ender process, emit events on status change"""
    previous_status = None
    while agent.is_alive():
        current_status = detect_agent_status(agent)
        if current_status != previous_status:
            await event_bus.emit({
                "type": "agent_status_changed",
                "agent_id": agent_id,
                "status": current_status,
                "timestamp": datetime.utcnow().isoformat(),
            })
            previous_status = current_status
        await asyncio.sleep(0.5)  # Check every 500ms
```

### Frontend (React)

```typescript
// src/hooks/useAgentStatus.ts
export function useAgentStatus() {
  const [agents, setAgents] = useState<Agent[]>([]);

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws/agents");

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      if (message.type === "agent_status_changed") {
        setAgents((prev) =>
          prev.map((a) =>
            a.id === message.agent_id
              ? { ...a, status: message.status }
              : a
          )
        );
      }
    };

    return () => ws.close();
  }, []);

  return agents;
}
```

---

## Consequences

### Positive
✅ **Real-time updates** — Status changes pushed immediately (sub-second latency)
✅ **Efficient** — No unnecessary polling; only sends data when status changes
✅ **Scalable** — Can handle 10+ concurrent Enders with minimal overhead
✅ **Future-proof** — Bidirectional; can add Ender control commands later (Phase 3)
✅ **Standard pattern** — Widely understood and supported

### Negative
❌ **Complexity** — More code to maintain than polling
❌ **Connection management** — Need to handle reconnects, cleanup, heartbeats
❌ **Debugging harder** — Async debugging is trickier than synchronous polling
❌ **Potential race conditions** — Status change during client disconnect

### Mitigation Strategies
- Write comprehensive tests for WebSocket event ordering
- Add request deduplication logic (don't emit duplicate events)
- Implement graceful reconnection in frontend
- Add logging for all connection state changes

---

## Testing Strategy

**Unit Tests:**
- Event bus emit/subscribe/unsubscribe logic
- Ender status detection logic
- WebSocket message serialization

**Integration Tests:**
- Spawn Ender → verify event emitted
- Multiple clients connect → all receive events
- Client disconnects → cleanup successful
- Concurrent Ender spawns → all events delivered

**Load Tests:**
- 10 concurrent Enders with 5 concurrent clients
- Measure latency, throughput, memory usage

---

## Related Decisions

- ADR-001: FastAPI + SQLAlchemy stack (enables async WebSocket)
- Phase 2 Priority: WebSocket is item #3 (after research spike and PM specs)
- DECISION_LOG.md: Phase 2 priority order (2026-02-24)

---

## Questions & Answers

**Q: Why not use Socket.io?**
A: Native WebSocket is sufficient for our use case; Socket.io adds ~200KB and unnecessary complexity.

**Q: What if network is slow and events pile up?**
A: We drop old events (QueueFull exception) to keep latency low. This is acceptable for status updates (latest status is what matters).

**Q: How do we handle client reconnects?**
A: Frontend detects connection close, retries exponential backoff. On reconnect, frontend does fresh API call to get current state, then listens for updates.

**Q: Can we add Ender control commands later (Phase 3)?**
A: Yes! Bidirectional WebSocket makes this easy. Frontend sends JSON command, backend executes.

---

## Supersedes

None (new architecture for Phase 2)

---

## Superseded By

(none yet — will be updated if we change approach)

---

**Approved By:** CTO (Ardjet)
**Reviewed By:** Engineer (Inhert) — Implementation review pending
**Next Step:** Implement in Phase 2 Week 1-2
