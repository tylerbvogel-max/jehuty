"""
Response time logging middleware for API latency measurement.

Action Spec: Caching Strategy Decision
Decision: No caching now. Measure API response times for 14 days.
Gate: If Day 1 baseline 95th% > 150ms on any endpoint, escalate immediately.
Trigger: If 95th% > (baseline × 1.5) at Phase 2 retro, propose in-memory cache.

Log format: endpoint, method, response_time_ms, status, timestamp
"""

import logging
import re
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("jehuty.response_timer")

# Patterns for endpoints we're measuring (per Action Spec)
# 1. GET /agents/roles/        — Ender list
# 2. GET /agents/roles/{key}   — Single Ender status
# 3. POST /roles/{key}/chat    — Send message
# 4. GET /roles/{key}/messages  — Get messages
# Also covers legacy: GET /agents/, GET /agents/{id}, POST/GET /agents/{id}/chat|messages
_MONITORED_PATTERNS = [
    re.compile(r"^/agents/roles/?$"),                    # list all roles
    re.compile(r"^/agents/roles/[^/]+$"),                # single role status
    re.compile(r"^/roles/[^/]+/chat$"),                  # send chat message
    re.compile(r"^/roles/[^/]+/messages$"),              # get messages
    re.compile(r"^/agents/?$"),                          # legacy list
    re.compile(r"^/agents/[0-9a-f-]+$"),                 # legacy single agent
    re.compile(r"^/agents/[0-9a-f-]+/chat$"),            # legacy chat
    re.compile(r"^/agents/[0-9a-f-]+/messages$"),        # legacy messages
]


def _is_monitored(path: str) -> bool:
    return any(p.match(path) for p in _MONITORED_PATTERNS)


class ResponseTimerMiddleware(BaseHTTPMiddleware):
    """Logs response times for monitored API endpoints.

    Only emits log lines for the endpoints specified in the caching
    strategy Action Spec. Uses perf_counter for high-resolution timing.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path
        method = request.method

        if not _is_monitored(path):
            return await call_next(request)

        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000

        logger.info(
            "endpoint=%s method=%s response_time_ms=%.2f status=%d timestamp=%.0f",
            path,
            method,
            elapsed_ms,
            response.status_code,
            time.time(),
        )

        return response
