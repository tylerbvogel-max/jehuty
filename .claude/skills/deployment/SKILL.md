---
name: deployment
description: Build, serve, restart, health checks, monitoring
---

# Deployment Skill

## When to Use This Skill
Apply this knowledge when the task involves:
- Building and serving the application
- Restarting services after code changes
- Health checks and monitoring
- Process management
- Environment configuration
- Troubleshooting deployment issues

## Key Capabilities
- **Build Pipeline**: Frontend build (Vite), backend startup (uvicorn)
- **Process Management**: Starting, stopping, restarting services
- **Health Monitoring**: Health endpoints, log analysis, WebSocket status
- **Configuration**: Environment variables, .env files, settings
- **Troubleshooting**: Port conflicts, stale processes, build errors

## Jehuty Deployment

### Start Backend
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Build Frontend
```bash
cd frontend
npm run build  # Output: frontend/dist/
```

### Restart via API
```bash
curl -X POST http://localhost:8000/admin/restart
```

### Health Check
```bash
curl http://localhost:8000/health
# {"status": "ok", "service": "jehuty"}
```

## Common Issues and Fixes

### Port Already in Use
```bash
fuser -k 8000/tcp   # Kill process on port 8000
# Then restart normally
```

### Stale Frontend Build
Symptoms: UI doesn't reflect code changes after refresh.
Fix: `cd frontend && npm run build` — the backend serves from `frontend/dist/`.

### Process Won't Stop
```bash
# Find the PID
pgrep -f "uvicorn app.main"
# Kill it
kill -9 <PID>
```

### Exit Code 144
Caused by `pkill` killing its own process tree. Solution: use the `/admin/restart` endpoint or separate kill/start into independent commands.

## Best Practices
- Always build frontend after source changes before testing in browser
- Use `--reload` flag during development for auto-restart on file changes
- Check `/tmp/jehuty_response_times.log` for performance monitoring
- Use the Restart button on Dashboard instead of manual pkill
- Verify backend is running with `/health` endpoint before testing
