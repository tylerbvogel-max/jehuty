# Day 1 Baseline Measurement Plan
**Action Spec:** Caching Strategy Decision
**Started:** 2026-02-26 14:10 UTC
**Target:** 24-hour baseline collection (through 2026-02-26 EOD)
**Gate:** If 95th% > 150ms on ANY endpoint at EOD, escalate to CTO and pause Phase 2

## What We're Measuring

Three endpoints (plus legacy variants):

1. **`GET /agents/roles/`** — List all active roles/Enders (main endpoint)
2. **`GET /agents/roles/{role_key}`** — Get single role status
3. **`POST /roles/{role_key}/chat`** — Send chat message (includes Claude invocation time)

Expected behavior:
- `/agents/roles/` and `/agents/roles/{role_key}`: Database queries, should be <100ms
- `/roles/{role_key}/chat`: Calls Claude, will be 5-30 seconds (this is OK — it's not what we're caching)

## Logging Setup

**Backend logging:** `logging.basicConfig()` writes to `/tmp/jehuty_response_times.log`
**Middleware:** `ResponseTimerMiddleware` logs matched requests at INFO level
**Format:** `endpoint, method, response_time_ms, status, timestamp`

## Analysis Tools

**Script:** `backend/scripts/analyze_baseline.py`
**Usage:**
```bash
python scripts/analyze_baseline.py --print-report
```

**Output:** JSON file at `/tmp/jehuty_baseline.json` + human-readable report

## Day 1 Baseline Check (EOD Feb 26)

At end of day, run:
```bash
cd backend && source venv/bin/activate
python scripts/analyze_baseline.py --print-report
```

### Gate Criteria

**PASS (Proceed with Phase 2):**
- All endpoints: 95th% ≤ 150ms

**FAIL (Escalate to CTO):**
- Any endpoint: 95th% > 150ms
- Action: Pause Phase 2, investigate architecture issue, fix, re-baseline

## Notes

- Chat endpoint will likely show high response times due to Claude invocation — this is expected and correct
- Legacy `/agents/` endpoint may show variance due to low sample count early on
- Full 24-hour baseline will provide more stable statistics
- Once baseline gate passes, measurement continues through Mar 15 for full Phase 2 measurement period
