---
name: performance
description: Profiling, optimization, caching, bundle analysis
---

# Performance Skill

## When to Use This Skill
Apply this knowledge when the task involves:
- Profiling slow endpoints or page loads
- Optimizing database queries
- Implementing caching strategies
- Reducing frontend bundle size
- Identifying memory leaks or CPU bottlenecks
- Benchmarking before/after changes

## Key Capabilities
- **Backend Profiling**: Request timing, query analysis, async bottlenecks
- **Frontend Profiling**: React render cycles, bundle analysis, lazy loading
- **Caching**: In-memory, HTTP cache headers, memoization, prompt caching
- **Database**: Query optimization, indexing, N+1 detection, connection pooling
- **Bundle Optimization**: Code splitting, tree shaking, dynamic imports

## Measurement First
Never optimize without measuring. Jehuty already logs response times to `/tmp/jehuty_response_times.log`.

```bash
# Check slowest endpoints
grep "response_time" /tmp/jehuty_response_times.log | sort -t= -k2 -rn | head -20

# Frontend bundle analysis
cd frontend && npx vite-bundle-visualizer
```

## Backend Optimization Patterns

### SQLAlchemy Query Optimization
```python
# Bad: N+1 query
agents = await db.execute(select(Agent))
for agent in agents:
    messages = await db.execute(select(Message).where(Message.agent_id == agent.id))

# Good: Eager loading
from sqlalchemy.orm import selectinload
agents = await db.execute(
    select(Agent).options(selectinload(Agent.messages))
)
```

### Response Caching
```python
# Simple time-based cache (already used for claude-status)
_cache: dict = {"data": None, "ts": 0}
TTL = 120  # seconds

async def get_cached():
    if _cache["data"] and time.time() - _cache["ts"] < TTL:
        return _cache["data"]
    result = await expensive_operation()
    _cache["data"] = result
    _cache["ts"] = time.time()
    return result
```

## Frontend Optimization Patterns
- Use `React.memo` for components that re-render unnecessarily
- Use `useMemo` / `useCallback` for expensive computations
- Lazy-load routes with `React.lazy` + `Suspense`
- Virtualize long lists (react-window, react-virtualized)
- Optimize images: compress, use appropriate formats, lazy load

## Best Practices
- Profile before optimizing — intuition is often wrong
- Set a performance budget (e.g., page load < 2s, API < 200ms)
- Optimize the critical path first, ignore cold paths
- Cache at the right layer (don't cache too early or too broadly)
- Monitor after deploying optimizations to confirm improvement
