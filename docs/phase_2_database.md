# Phase 2 — Database Layer Reference

This document outlines the design, files, and step-by-step instructions for Phase 2: Database Layer. Keep this open as you build or review.

## Objective
Establish an asynchronous database interaction layer using SQLAlchemy 2.0 and `asyncpg`. Model all 9 domain entities with explicit UUID primary keys, timestamp mixins, soft-delete indicators, indices, and relationships. Set up Alembic for async migrations.

---

## 📋 Requirements

### User Stories
- **As a developer**, I want all domain entities modeled with consistent UUID primary keys and timestamps, so every record is traceable and soft-deletable from day one.
- **As a developer**, I want Alembic migrations working so I can evolve the schema safely without dropping and recreating tables.
- **As a developer**, I want a seed script that populates sample data, so I can immediately test routes against realistic data without manual DB inserts.
- **As a senior engineer reviewing this code**, I want to see explicit indexes on all foreign keys and filter columns, so query performance is considered early — not after a production slow-down.

### Acceptance Criteria
- [ ] `alembic upgrade head` creates all 9 tables in PostgreSQL without errors
- [ ] Every table has `id` (UUID), `created_at`, `updated_at`, and `deleted_at` columns
- [ ] The `tasks` table has explicit indexes on `org_id`, `project_id`, `assignee_id`, `status`, and `deleted_at`
- [ ] `TaskStatus` and `TaskPriority` are stored as PostgreSQL enum types (not arbitrary strings)
- [ ] All relationships use `back_populates` (not `backref`)
- [ ] `scripts/seed.py` creates at least: 2 orgs, 3 users (one admin, one member, one viewer), 2 projects, 5 tasks, 3 labels, and 2 comments
- [ ] Running a query with `echo=True` against tasks + labels shows **no N+1 queries** (selectinload used)
- [ ] `alembic downgrade -1` successfully reverses the initial migration

### Data Model After This Phase

| Table | Key Columns | Relationships |
|-------|-------------|---------------|
| `organizations` | name, slug | → users, → projects |
| `users` | email, hashed_password, role, org_id | → organization, → assigned tasks |
| `projects` | name, description, org_id | → organization, ↔ members (M2M), → tasks |
| `project_members` | user_id, project_id, role | Join table for project ↔ user |
| `tasks` | title, description, status, priority, due_date, project_id, assignee_id, org_id | → project, → assignee, ↔ labels (M2M), → comments |
| `comments` | body, task_id, author_id | → task, → author |
| `labels` | name, color, org_id | ↔ tasks (M2M) |
| `task_labels` | task_id, label_id | Join table for task ↔ label |
| `attachments` | filename, path, content_type, size, task_id | → task |
| `notifications` | message, type, user_id, read_at | → user |
| `activity_logs` | action, entity_type, entity_id, user_id, changes (JSON) | → user |

---

## Checklist

- [ ] Add dependencies: `sqlalchemy`, `asyncpg`, `alembic`
- [ ] Implement base mixins in `app/db/base.py`:
  - `UUIDMixin`: UUID v4 primary keys
  - `TimestampMixin`: `created_at`, `updated_at`, `deleted_at` (soft delete index)
- [ ] Configure async database session in `app/db/session.py`:
  - `create_async_engine(DATABASE_URL, pool_size=10, max_overflow=20)`
  - `async_sessionmaker(bind=engine, expire_on_commit=False)`
- [ ] Define models in `app/db/models/`:
  - `user.py`, `organization.py`, `project.py`, `task.py`, `comment.py`, `label.py`, `attachment.py`, `notification.py`, `activity_log.py`
  - Re-export all models in `app/db/models/__init__.py`
- [ ] Initialize and configure Alembic for async migrations:
  - Run `alembic init alembic`
  - Configure `alembic/env.py` to import `Base.metadata` and execute `run_async_migrations()`
- [ ] Generate & inspect initial schema revision: `alembic revision --autogenerate -m "initial_schema"`
- [ ] Run migration: `alembic upgrade head`
- [ ] Create initial seed script `scripts/seed.py`

---

## Key Architecture Patterns

### 1. Base Mixins (`app/db/base.py`)
```python
import uuid
from datetime import datetime
from sqlalchemy import func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class UUIDMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(default=None, index=True)
```

### 2. Async Engine & Session Factory (`app/db/session.py`)
```python
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=10,
    max_overflow=20,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
```

---

## 📍 STOP POINT 2.A — ORM & Migrations Check

- [ ] Why use UUIDs instead of auto-incrementing integers as primary keys?
- [ ] What is the N+1 query problem? How do `selectinload` vs `joinedload` solve it?
- [ ] Why do we set `deleted_at` instead of executing a SQL `DELETE` query?
- [ ] What schema changes does Alembic autogenerate NOT detect automatically?

---

## Verification Tasks

1. Run Alembic migrations: `alembic upgrade head`.
2. Inspect PostgreSQL tables via `docker exec -it taskflow_db psql -U postgres -d taskflow -c "\dt"`.
3. Execute seed script `uv run python scripts/seed.py` and verify records are populated.
