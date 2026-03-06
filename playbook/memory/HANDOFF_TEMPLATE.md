# Session Handoff Template

**Purpose:** A structured summary of what was accomplished and what the next Ender needs to know.

**Instructions:**
- Copy this template to `agents/{role}/memory/handoff.md`
- Fill it out at the END of your session (takes ~10 minutes)
- This file is overwritten each session (not appended)
- Be concise but specific — next Ender is reading this to context-switch in

---

## Session Handoff — {AGENT_NAME} — {DATE}

### What Was Accomplished

#### Completed Tasks
- [ ] Task 1: [brief description of what was done]
- [ ] Task 2: [brief description of what was done]

#### In-Progress Tasks
- [ ] Task A: [% complete — what's left?]
- [ ] Task B: [% complete — what's left?]

#### Key Decisions Made
- **Decision 1:** [What was decided and why? Link to playbook/memory/DECISION_LOG.md if applicable]
- **Decision 2:** [What was decided and why?]

#### Code/Files Changed
- `file1.py` — [What changed and why?]
- `file2.tsx` — [What changed and why?]

---

### What's Next (Priority Order)

1. **[Task Name]** — [Why is this next? What enables it?]
2. **[Task Name]** — [Why is this next?]
3. **[Task Name]** — [Why is this next?]

---

### Blockers & Open Questions

#### Blocking Issues
- **[Issue Title]** — [What's blocking? What do we need to decide/resolve?]
  - **Impact:** [What breaks if this isn't resolved?]
  - **Owner:** [Who should resolve this?]
  - **ETA:** [When do we need this resolved?]

#### Open Questions
- **Q1:** [What are we unsure about?]
  - **Relevant to:** [Which task/feature?]
  - **Owner:** [Who should answer this?]
- **Q2:** [Another question?]

#### Dependencies
- Waiting on [Ender/Role] for [what?]. Expected [when?]
- Waiting on [decision/external event]. Expected [when?]

---

### Context for Next Session

#### Current State
- What phase are we in? (MVP / Phase 2 / etc.)
- What's the overall goal right now?
- Any recent project-state.md changes we should know about?

#### Key Files to Know
- `[File]` — [Why is this important right now?]
- `[File]` — [Why is this important right now?]

#### Reminders
- [Any gotchas or things to remember?]
- [Any tools/commands that need to run?]
- [Any credentials or environment setup needed?]

---

### Learnings & Observations

**What went well:**
- [Achievement 1]
- [Achievement 2]

**What was challenging:**
- [Blocker 1]
- [Blocker 2]

**Ideas for next session:**
- [Improvement 1]
- [Improvement 2]

---

### Coordination Notes

**For [Next Ender Role]:**
- [Any special context they need to know?]
- [Questions they should answer?]
- [Decisions they need to make?]

**For Orchestrator (Aumaan):**
- [Status update for project-state.md?]
- [Risks or issues to escalate?]
- [Resources needed?]

---

### Sign-Off

| Field | Value |
|-------|-------|
| **Ender** | [Your role name] |
| **Date** | [Session end date/time] |
| **Session Duration** | [How long did you work?] |
| **Commit Hash** | [Latest git commit from this session] |
| **Next Session ETA** | [When should this role work again?] |

---

## Example: Filled-Out Handoff

```markdown
## Session Handoff — Engineer (Inhert) — 2026-02-25

### What Was Accomplished

#### Completed Tasks
- [x] Implemented JWT refresh token endpoint in backend
- [x] Added 401 retry logic to mobile API client
- [x] Wrote tests for token refresh flow

#### In-Progress Tasks
- [ ] Add token expiration UI feedback: 40% complete
  - Next: Implement countdown timer in auth context

#### Key Decisions Made
- **Decision:** Use in-memory access token + SecureStore refresh token
  - Rationale: Prevents token leakage on device, while keeping auth responsive
  - Link: See DECISION_LOG.md entry 2026-02-25

#### Code/Files Changed
- `backend/app/routers/auth.py` — Added `/auth/refresh` endpoint
- `mobile/src/api/client.ts` — Added retry logic for 401s
- `mobile/src/contexts/AuthContext.tsx` — Integrated refresh flow

---

### What's Next (Priority Order)

1. **Token expiration UI feedback** — User needs to know when they're about to be logged out. Blocked by: need PM approval on design.
2. **API integration tests** — Zero test coverage on the token refresh flow. High risk for Phase 2.
3. **Error messaging** — Refresh failures should display user-friendly errors instead of "Invalid token".

---

### Blockers & Open Questions

#### Blocking Issues
- **Design review needed on token expiration UI** — PM (Nephtis) hasn't approved design yet
  - Impact: Can't implement without design spec
  - Owner: PM
  - ETA: End of day 2026-02-26

#### Open Questions
- **Should we log token refreshes?** For debugging or compliance?
  - Relevant to: Token refresh logging/audit trail
  - Owner: CTO (Ardjet)
- **Mobile token rotation strategy?** Do we rotate on every refresh or periodically?
  - Relevant to: Security hardening
  - Owner: CTO

#### Dependencies
- Waiting on CTO (Ardjet) for security review of token rotation approach. Expected 2026-02-26.

---

### Context for Next Session

#### Current State
- We're in Phase 1 MVP — just shipped base auth, now hardening it
- Focus is on getting token refresh solid before Phase 2
- All other auth features (password reset, MFA) are Phase 2+

#### Key Files to Know
- `backend/alembic/versions/` — Migration for new refresh_token_hash column (already applied)
- `mobile/src/hooks/useAuth.ts` — Main auth hook that orchestrates the refresh logic

#### Reminders
- Backend tests: `pytest backend/app/tests/test_auth.py`
- Mobile tests: `npm test -- AuthContext`
- SecureStore API doesn't work in web/Windows — if testing on desktop, need to mock

---

### Learnings & Observations

**What went well:**
- Token refresh logic is much simpler than expected — just re-hash + compare
- Writing tests first actually saved time — caught 2 bugs before integration

**What was challenging:**
- Understanding SecureStore async API — not well documented
- Figuring out retry timing — too fast = spam, too slow = feels slow

**Ideas for next session:**
- Add request deduplication for token refresh (prevent multiple refresh requests in flight)
- Document the token flow in CLAUDE.md for next engineer

---

### Coordination Notes

**For QA (Dolores):**
- Token refresh is ready for testing
- Test plan: try making 3 requests after token expires, all should succeed
- Edge case: make 10 concurrent requests after expiry — should only see 1 refresh call

**For Orchestrator (Aumaan):**
- Phase 1 auth is ~80% done. Remaining: UI feedback + password reset backlog item
- Risk: If we don't implement password reset soon, users locked out if they forget
- No blockers on engineering — just waiting on design + CTO security review

---

### Sign-Off

| Field | Value |
|-------|-------|
| **Ender** | Engineer (Inhert) |
| **Date** | 2026-02-25, 6 PM |
| **Session Duration** | 8 hours |
| **Commit Hash** | `a3f5e2c` (Implement JWT refresh token endpoint) |
| **Next Session ETA** | 2026-02-26, 10 AM |
```

---

## Guidelines for Good Handoffs

### ✅ DO:
- **Be specific.** Instead of "worked on auth", say "implemented JWT refresh token endpoint with retry logic and 100% test coverage".
- **Include context.** Why did you make decisions? What changed since last session?
- **Flag blockers early.** If something is stuck, escalate immediately rather than hoping next session will fix it.
- **Call out dependencies.** What does the next task depend on? Is it ready?
- **Write for clarity.** Use short sentences, bullet points, tables. Assume next Ender is context-switching in.
- **Link to decisions.** If you made a decision, reference the decision log.
- **Mention learnings.** What will help the next Ender avoid the same pain points?

### ❌ DON'T:
- **Vague status.** "Worked on API" — too vague. "Implemented OAuth2 with PKCE for mobile clients" — specific.
- **Assume continuity.** Even if same Ender, assume 24h memory loss. Restate context.
- **Forget to commit.** Include the git commit hash so next Ender can see exactly what changed.
- **Leave blockers hanging.** If stuck, explain why AND who can help.
- **Make it too long.** Handoffs should be 1-3 pages. If longer, some tasks can wait for next sprint.

---

## When to Write a Handoff

- End of every Ender session
- Before handing off to a different Ender (add context for them)
- End of a project phase (make it a comprehensive summary)
- NOT during the session -- wait until end
- NOT if task is trivial (but still write something brief)

---

## Common Handoff Scenarios

### Scenario 1: Passing to Same Role Next Session
```
## Session Handoff — [Role] — [Date]

### What Was Accomplished
- Completed X
- 40% through Y

### What's Next (Priority Order)
1. Finish Y (10 more hours)
2. Start Z (dependencies ready)

### Blockers
[Any?]

### Sign-Off
- Duration: 8 hours
- Next session: tomorrow, 10 AM
```

### Scenario 2: Passing to Different Role
```
## Session Handoff — [Role] — [Date]

### What Was Accomplished
- Completed X (handoff to [Next Role])
- Added decision log entry (see DECISION_LOG.md)

### What's Next (Priority Order)
1. **FOR [NEXT ROLE]:** Review handoff, then [specific task]

### Context for Next Role
- Why this matters: [explain]
- Files to know: [list]
- Decisions made: [link]
- Questions for [Next Role]: [ask specific things]

### Sign-Off
- Estimated effort for next phase: [X hours]
```

### Scenario 3: Blocker / Stuck
```
## Session Handoff — [Role] — [Date]

### What Was Accomplished
- Investigated Y, identified blocker

### Blockers & Open Questions
- **BLOCKING:** Can't implement X without decision on [topic]
  - Owner: [Role]
  - Impact: Blocks [task]
  - ETA: Need by [date]

### What's Next
- Can't proceed until blocker resolved
- Recommend: [Next Ender] should focus on [alternative task] while waiting

### Sign-Off
- Escalated to: [Role] for decision
```

---

**Always remember:** A good handoff is a gift to your future self or next Ender. It's the difference between "jump right in" and "spend 2 hours figuring out what happened".
