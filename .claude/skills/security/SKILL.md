---
name: security
description: Input validation, auth patterns, secrets management, vulnerability checks
---

# Security Skill

## When to Use This Skill
Apply this knowledge when the task involves:
- Validating user input or API parameters
- Managing secrets, API keys, or credentials
- Reviewing code for security vulnerabilities
- Implementing authentication or authorization
- Handling file uploads safely
- Preventing common web vulnerabilities (XSS, CSRF, injection)

## Key Capabilities
- **Input Validation**: Pydantic schemas, type checking, sanitization
- **Secrets Management**: .env files, gitignore patterns, credential rotation
- **Common Vulnerabilities**: XSS, CSRF, SQL injection, path traversal
- **File Upload Safety**: Type validation, size limits, path sanitization
- **Dependency Security**: Auditing packages, known vulnerabilities

## Security Checklist
- [ ] No secrets in code or git history (.env, API keys, passwords)
- [ ] Input validated before processing (Pydantic schemas)
- [ ] File uploads validated (type, size, path)
- [ ] SQL queries parameterized (SQLAlchemy ORM handles this)
- [ ] Error messages don't leak internal details
- [ ] Dependencies up to date (`pip audit`, `npm audit`)

## Jehuty-Specific Security

### Files to Never Commit
```gitignore
.env
*.sqlite
*.db
credentials.json
**/secrets/
uploads/
```

### Input Validation Pattern
```python
# Always validate via Pydantic schema
class RoleActivation(BaseModel):
    role: str
    model_id: str

    @validator('role')
    def role_must_be_valid(cls, v):
        if v not in VALID_ROLES:
            raise ValueError(f'Invalid role: {v}')
        return v

    @validator('model_id')
    def model_must_be_valid(cls, v):
        if v not in VALID_MODEL_IDS:
            raise ValueError(f'Invalid model: {v}')
        return v
```

### File Upload Safety
```python
ALLOWED_TYPES = {'image/png', 'image/jpeg', 'image/gif', 'image/webp'}
MAX_SIZE = 10 * 1024 * 1024  # 10MB

async def safe_upload(file: UploadFile):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, "Invalid file type")
    content = await file.read()
    if len(content) > MAX_SIZE:
        raise HTTPException(400, "File too large")
    # Use sanitized filename, never trust user input
    safe_name = f"{uuid4().hex}{Path(file.filename).suffix}"
    return safe_name
```

## Best Practices
- Never trust user input — validate everything server-side
- Use Pydantic models for all API inputs
- Keep secrets in .env, never in code
- Log security events (failed auth, invalid input) but don't log secrets
- Review `git diff` before committing to catch accidental secret exposure
- Run `pip audit` and `npm audit` periodically
- Principle of least privilege — only grant the access that's needed
