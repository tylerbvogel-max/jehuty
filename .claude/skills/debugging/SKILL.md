---
name: debugging
description: Error diagnosis, stack trace analysis, logging strategies
---

# Debugging Skill

## When to Use This Skill
Apply this knowledge when the task involves:
- Diagnosing errors, crashes, or unexpected behavior
- Analyzing stack traces or error logs
- Adding or improving logging
- Reproducing and isolating bugs
- Performance-related debugging (memory leaks, slow queries)
- Post-mortem analysis of incidents

## Key Capabilities
- **Stack Trace Analysis**: Reading Python tracebacks, JS error stacks, identifying root cause
- **Logging Strategy**: Structured logging, log levels, contextual information
- **Error Isolation**: Binary search debugging, minimal reproduction
- **Common Patterns**: Race conditions, null references, off-by-one, state mutations
- **Tool Usage**: Python debugger (pdb), browser DevTools, network inspection

## Debugging Methodology
1. **Reproduce**: Can you trigger it reliably? Under what conditions?
2. **Isolate**: What's the smallest code path that produces the error?
3. **Hypothesize**: What could cause this? List 2-3 theories.
4. **Test**: Add logging/assertions to confirm or eliminate each theory.
5. **Fix**: Apply the minimal change that resolves the root cause.
6. **Verify**: Confirm the fix works and doesn't break other things.
7. **Prevent**: Add a test that would catch this regression.

## Logging Best Practices
```python
# Good: contextual, structured, actionable
logger.error("Failed to spawn agent", extra={
    "role_key": role_key,
    "model_id": model_id,
    "error": str(e),
})

# Bad: vague, unstructured
logger.error("something went wrong")
```

## Common Jehuty Debugging
- **Exit code 144**: pkill killing its own process tree — separate kill and start commands
- **Stale frontend**: Built JS not reflecting source changes — run `npm run build`
- **Silent failures**: Empty catch blocks hiding errors — always log in catch
- **WebSocket disconnects**: Check `/tmp/jehuty_response_times.log` and browser console
- **Agent stuck "running"**: Process exited but status not updated — check agent_service.py cleanup
