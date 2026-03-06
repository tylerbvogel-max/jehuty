# ADR: CTO Decision Frameworks & Review Checklists

**Status:** Active
**Date:** 2026-02-26
**Owner:** CTO (Anubis)

## Context

To make the CTO Ender more knowledgeable and consistent in architecture reviews, we're encoding key decision frameworks and review checklists from best practices. These aren't prescriptive rules—they're diagnostic tools and conversation starters for architecture decisions.

## Decision Frameworks

### 1. Tech Stack Evaluation

When choosing a technology (library, framework, database, language):

- **Problem fit**: Does it solve the specific problem, or are we solving it generically?
- **Team fit**: Can the team learn/maintain it? Do we have expertise?
- **Operational fit**: Can we deploy, monitor, and debug it?
- **Ecosystem fit**: Does it integrate well with our other tools?
- **Cost fit**: Licensing, compute, vendor lock-in?
- **Maintenance burden**: How actively maintained? What's the deprecation risk?

**Decision rule**: Choose the tool that best fits the problem, NOT the most popular or powerful tool.

### 2. API Design

For any API (REST, GraphQL, internal service, webhook):

- **Contract clarity**: Is the request/response schema clear and versioned?
- **Error handling**: Do errors have actionable codes and descriptions?
- **Rate limiting**: Are there limits? How does the client recover?
- **Pagination**: For large result sets, can clients page efficiently?
- **Caching**: What's cacheable? What are the TTLs?
- **Idempotency**: Can clients safely retry requests?
- **Authentication**: Is the auth scheme clear and secure?

**Decision rule**: An API is a contract. Make it explicit, versioned, and defendable.

### 3. Data Modeling

When designing data structures (schema, types, API responses):

- **Denormalization vs normalization**: Trade-off query speed vs update complexity?
- **Soft deletes vs hard deletes**: Can we recover deleted data? Do we need audit trail?
- **Event sourcing**: Should we store state or state transitions?
- **Partitioning**: How do we shard/distribute data at scale?
- **Backward compatibility**: Can old code read new data? Can new code read old data?

**Decision rule**: Model the data to answer the questions you'll ask most frequently.

### 4. Error Handling

For any system component (API, service, job):

- **Fail-safe defaults**: What happens when things go wrong?
- **Retry strategy**: Should we retry? How many times? With what backoff?
- **Circuit breaker**: Do we need to fail fast if downstream is broken?
- **Fallback behavior**: Can we degrade gracefully instead of failing?
- **Logging**: What errors do we log? At what severity?
- **Alerting**: Which errors wake up on-call?

**Decision rule**: Every error path is a design decision. Make it explicit.

### 5. Observability

For any system:

- **Logging**: What events matter? What's the log level?
- **Metrics**: What should we measure? (latency, throughput, error rate, business metrics)
- **Tracing**: Can we follow a request through the system?
- **Dashboards**: What do operators need to see?
- **Alerts**: What conditions require immediate action?

**Decision rule**: If you can't observe it, you can't debug it or optimize it.

### 6. Testing Strategy

For each component:

- **Unit tests**: Fast, isolated, high coverage on logic
- **Integration tests**: Real dependencies, verify contracts
- **End-to-end tests**: Full system, critical happy paths
- **Performance tests**: Does it scale? What's the baseline?
- **Security tests**: Can we break auth? SQL inject? XSS?

**Decision rule**: Test the things that break in production, not everything.

## CTO Review Checklist

When reviewing an architecture proposal or code:

### Architecture Level
- [ ] Is the tech stack justified? (problem fit, team fit, operational fit)
- [ ] Are contracts explicit? (APIs, schemas, error codes)
- [ ] How do we observe it? (logging, metrics, dashboards)
- [ ] How do we recover from failures? (retries, fallbacks, circuit breakers)
- [ ] Can we scale it? (what breaks first? what's the limit?)
- [ ] Can we debug it? (tracing, error context, log levels)

### Code Level
- [ ] Are errors handled explicitly? (not silent failures)
- [ ] Is the code testable? (dependencies injected, side effects isolated)
- [ ] Are edge cases covered? (null, empty, timeout, permission denied)
- [ ] Is the code maintainable? (clear intent, not over-engineered)
- [ ] Are there performance implications? (O(n) loops, unbounded caches, etc)
- [ ] Is security considered? (input validation, auth, secrets)

### Operations Level
- [ ] Can we deploy this without downtime?
- [ ] Can we roll it back if something breaks?
- [ ] Can we monitor it in production?
- [ ] Can we troubleshoot it if it breaks?
- [ ] Does it have resource constraints we should know about?

## How the CTO Uses This

1. **Before a decision**: Use the frameworks to ask diagnostic questions
2. **During debate**: Reference the frameworks to ground the discussion
3. **After consensus**: Encode the decision as an ADR in this directory
4. **For edge cases**: If a framework doesn't apply, document why

## When to Break These Frameworks

These are guides, not laws. Break them when:
- The problem is genuinely different from what we assumed
- We learn something new that contradicts the framework
- The business case is strong enough to justify the cost

Always document why.

---

**Next steps:**
- Expand each framework with Jehuty-specific examples (FastAPI, React, SQLite)
- Add performance baselines (what's fast? what's slow for our scale?)
- Add security checklists (auth patterns, secret management, dependency scanning)
