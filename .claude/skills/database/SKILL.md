---
name: database
description: SQLAlchemy patterns, migrations, query optimization, schema design
---

# Database Skill

## When to Use This Skill
Apply this knowledge when the task involves:
- Designing or modifying database schemas
- Writing or optimizing SQLAlchemy queries
- Creating or running Alembic migrations
- Debugging database-related issues
- Adding indexes or constraints
- Data modeling decisions

## Key Capabilities
- **SQLAlchemy ORM**: Models, relationships, async sessions, query building
- **Alembic Migrations**: Auto-generate, manual migrations, rollback
- **Schema Design**: Normalization, denormalization trade-offs, constraints
- **Query Optimization**: Eager loading, indexing, avoiding N+1
- **SQLite Specifics**: Limitations, WAL mode, concurrent access patterns

## Jehuty Database Stack
- **SQLite** with WAL mode (sufficient for single-user)
- **SQLAlchemy** async ORM with `async_session`
- **Alembic** for schema migrations
- Database file: auto-created on first run

## Common Patterns

### Async Query
```python
from app.database import async_session
from sqlalchemy import select

async with async_session() as db:
    result = await db.execute(
        select(Agent).where(Agent.role == role_key)
    )
    agent = result.scalar_one_or_none()
```

### Creating a Migration
```bash
cd backend
alembic revision --autogenerate -m "add index on messages role_context"
alembic upgrade head
```

### Adding an Index
```python
# In the model
class Message(Base):
    __tablename__ = "messages"
    # ... columns ...
    __table_args__ = (
        Index("ix_messages_role_context", "role_context"),
        Index("ix_messages_created_at", "created_at"),
    )
```

### Relationship Loading
```python
# Eager load to avoid N+1
from sqlalchemy.orm import selectinload
stmt = select(Agent).options(selectinload(Agent.conversations))
```

## Best Practices
- Always use migrations for schema changes (never alter DB directly)
- Add indexes on columns used in WHERE and ORDER BY clauses
- Use `scalar_one_or_none()` when expecting 0 or 1 result
- Use `scalars().all()` when expecting multiple results
- Keep transactions short — don't hold locks while doing I/O
- Test migrations both upgrade and downgrade paths
- SQLite: avoid high-concurrency writes (OK for Jehuty's single-user model)
