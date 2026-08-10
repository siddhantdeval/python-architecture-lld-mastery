# TaskFlow API — Developer Reference Guide

> **How to use this doc**: Keep this open in a split pane alongside your code.
> Every phase has a checklist. Every stop point has quiz questions — answer them before moving forward.
> This is a living document. Update your progress as you go.

---

## ⚡ Quick Reference Card

> Flip here first when you forget something.

### The Golden Rule: Layer Responsibilities

```
┌─────────────────────────────────────────────────────────────────┐
│  Route      → HTTP only. Parse request. Call service. Return.   │
│  Service    → Business logic only. No DB. No HTTP.              │
│  Repository → DB only. No logic. No HTTP.                       │
│  Schema     → Data shape + validation only. No logic.           │
└─────────────────────────────────────────────────────────────────┘
```

> If you're unsure where code goes, ask: "Does this belong to HTTP, business rules, or database?" — then put it in the right layer.

### Standard API Response Envelope

```json
// Success (single item)
{ "data": { "id": "...", "title": "Fix bug" }, "meta": null }

// Success (list)
{ "data": [...], "meta": { "page": 1, "total": 42, "limit": 20, "offset": 0 } }

// Error
{ "error": { "code": "TASK_NOT_FOUND", "message": "Task not found", "details": {} } }
```

### Daily Dev Commands

```bash
# Start full stack
docker-compose up -d

# Run app with hot reload
uv run uvicorn app.main:app --reload --port 8000

# Run migrations
uv run alembic upgrade head

# Generate a new migration
uv run alembic revision --autogenerate -m "describe what changed"

# Run tests
uv run pytest tests/ -v --cov=app --cov-report=term-missing

# Lint + format
uv run ruff check app/ && uv run ruff format app/

# Watch Redis activity
redis-cli MONITOR

# Celery worker (separate terminal)
uv run celery -A app.workers.celery_app worker --loglevel=info

# Celery beat scheduler (separate terminal)
uv run celery -A app.workers.celery_app beat --loglevel=info

# Seed development data
uv run python scripts/seed.py
```

---

## 📊 Progress Tracker

> Update this as you complete each phase and stop point.

| Phase | Name | Status | Stop Point | SP Status |
|-------|------|--------|------------|-----------|
| 0 | Async Mental Model | `[ ]` | 0.A Async Check | `[ ]` |
| 1 | Foundation & Config | `[x]` | 1.A Config Check | `[x]` |
| 2 | Database Layer | `[ ]` | 2.A ORM Check | `[ ]` |
| 3 | Authentication | `[ ]` | 3.A Auth Security | `[ ]` |
| 4 | Pydantic v2 Deep Dive | `[ ]` | 4.A Pydantic Check | `[ ]` |
| 5 | Core CRUD + Repository | `[ ]` | 5.A Architecture | `[ ]` |
| 6 | RBAC & Tenant Security | `[ ]` | 6.A Security Audit | `[ ]` |
| 7A | FastAPI BackgroundTasks | `[ ]` | 7.A BG Check | `[ ]` |
| 7B | Celery + Redis | `[ ]` | 7.B Celery Check | `[ ]` |
| 8 | File Uploads | `[ ]` | 8.A Storage Check | `[ ]` |
| 9 | WebSockets | `[ ]` | 9.A WS Check | `[ ]` |
| 10 | Caching & Rate Limiting | `[ ]` | 10.A Cache Check | `[ ]` |
| 11 | Testing Strategy | `[ ]` | 11.A Test Check | `[ ]` |
| 12 | Observability | `[ ]` | 12.A Obs Check | `[ ]` |
| 13 | Production Polish | `[ ]` | — | — |

---

## 🗂️ Project Overview

**TaskFlow** is a multi-tenant SaaS task management API.
Think Jira/Asana backend. Every entity is chosen to teach a specific engineering pattern.

### Business Domain & What Each Entity Teaches

| Entity | What It Teaches |
|--------|-----------------|
| **Organization** | Multi-tenancy, tenant isolation, row-level scoping |
| **User** | Auth, password hashing, JWT claims, identity |
| **Project** | Ownership, membership, many-to-many relationships |
| **Task** | Core CRUD, enums, soft deletes, timestamps, filtering |
| **Comment** | Nested resources, @mention parsing |
| **Label** | Many-to-many with association tables |
| **Attachment** | File I/O, streaming responses, storage abstraction |
| **Notification** | WebSockets, real-time event broadcasting |
| **ActivityLog** | Audit trails, background event sourcing |

### Data Relationships

```
Organization
└── Users (members, with roles: admin / member / viewer)
└── Projects
    └── Project Members (many-to-many with Users)
    └── Tasks
        ├── Assignee (FK → User)
        ├── Labels (many-to-many)
        ├── Comments
        │   └── Author (FK → User)
        ├── Attachments
        └── ActivityLog entries
```

---

## 🛠️ Tech Stack

| Tool | Version | Purpose | Why This One |
|------|---------|---------|--------------|
| Python | 3.12 | Language | Latest stable; full async support |
| FastAPI | 0.115+ | Web framework | High perf, auto OpenAPI, native async |
| Pydantic | v2 | Validation + settings | v2 = 5-50x faster than v1; different API |
| SQLAlchemy | 2.0 (async) | ORM | Async-first; type-safe mapped columns |
| asyncpg | latest | PostgreSQL async driver | Required for async SQLAlchemy |
| PostgreSQL | 16 | Database | Real-world; JSON columns; constraints |
| Alembic | latest | DB migrations | SQLAlchemy's own migration tool |
| Redis | 7 | Cache + broker | In-memory; Pub/Sub; TTL support |
| Celery | 5 | Background task queue | Distributed; retry; scheduling |
| authlib | latest | JWT | Replaces unmaintained python-jose |
| Passlib + bcrypt | latest | Password hashing | Bcrypt: adaptive cost, built-in salt |
| pytest + pytest-asyncio | latest | Testing | Async-native test suite |
| httpx | latest | HTTP client (test + prod) | Async-native; replaces requests |
| factory_boy | latest | Test data factories | Maintainable test fixtures |
| structlog | latest | Structured logging | JSON logs; correlation IDs |
| Ruff | latest | Lint + format | Replaces flake8 + black + isort |
| uv | latest | Package manager | 10-100x faster than pip/poetry |
| Docker + Compose | latest | Local dev environment | Reproducible infra |

> **Warning**: Most online FastAPI tutorials use python-jose and Pydantic v1. They are outdated.
> When copying snippets, always verify the Pydantic API version.

---

## 📁 Project Structure

```
taskflow-api/
│
├── app/                              ← All application code lives here
│   │
│   ├── main.py                       ← App factory; lifespan events; middleware registration
│   │
│   ├── api/
│   │   ├── deps.py                   ← Shared DI: get_db, get_current_user, require_role
│   │   └── v1/
│   │       ├── router.py             ← Aggregates all v1 route modules
│   │       └── routes/
│   │           ├── auth.py           ← /auth/register, /auth/login, /auth/refresh, /auth/logout
│   │           ├── users.py          ← /users/me, /users/{id}
│   │           ├── organizations.py  ← /organizations + member management
│   │           ├── projects.py       ← /projects CRUD + membership
│   │           ├── tasks.py          ← /tasks full CRUD + filters + pagination
│   │           ├── comments.py       ← /tasks/{id}/comments
│   │           ├── attachments.py    ← /tasks/{id}/attachments, /attachments/{id}
│   │           └── ws.py             ← WebSocket /ws/notifications?token=...
│   │
│   ├── core/
│   │   ├── config.py                 ← Pydantic BaseSettings; reads .env file
│   │   ├── security.py               ← hash_password, verify_password, JWT utils (authlib)
│   │   ├── exceptions.py             ← Global exception handlers; error envelope
│   │   ├── middleware.py             ← CORS, rate limiting, request logging
│   │   └── responses.py             ← DataResponse[T], PaginatedResponse[T], ErrorResponse
│   │
│   ├── db/
│   │   ├── base.py                   ← DeclarativeBase + TimestampMixin + UUIDMixin
│   │   ├── session.py                ← Async engine, AsyncSessionLocal, get_db()
│   │   └── models/
│   │       ├── user.py               ← User, UserRole enum
│   │       ├── organization.py       ← Organization, OrgMembership (join table)
│   │       ├── project.py            ← Project, ProjectMember (join table)
│   │       ├── task.py               ← Task, TaskStatus enum, TaskPriority enum
│   │       ├── comment.py            ← Comment
│   │       ├── label.py              ← Label, TaskLabel (join table)
│   │       ├── attachment.py         ← Attachment
│   │       ├── notification.py       ← Notification
│   │       └── activity_log.py       ← ActivityLog
│   │
│   ├── schemas/                      ← Pydantic v2 schemas (never expose ORM models directly)
│   │   ├── common.py                 ← DataResponse, PaginatedResponse, ErrorResponse, PageParams
│   │   ├── auth.py                   ← LoginRequest, RegisterRequest, TokenResponse
│   │   ├── user.py                   ← UserResponse, UserUpdateRequest
│   │   ├── project.py                ← ProjectCreateRequest, ProjectResponse
│   │   ├── task.py                   ← TaskCreateRequest, TaskUpdateRequest, TaskResponse
│   │   ├── comment.py
│   │   └── attachment.py
│   │
│   ├── services/                     ← Business logic — NO direct DB calls, NO HTTP
│   │   ├── auth_service.py
│   │   ├── task_service.py
│   │   ├── project_service.py
│   │   └── notification_service.py
│   │
│   ├── repositories/                 ← DB access — NO business logic, NO HTTP
│   │   ├── base.py                   ← BaseRepository[T] with generic CRUD methods
│   │   ├── user_repository.py
│   │   ├── task_repository.py
│   │   ├── project_repository.py
│   │   └── notification_repository.py
│   │
│   ├── workers/
│   │   ├── celery_app.py             ← Celery app init; broker config
│   │   └── tasks/
│   │       ├── notifications.py      ← send_task_assignment_email, send_comment_notification
│   │       └── cleanup.py            ← expire_old_notifications, cleanup_orphaned_files
│   │
│   ├── cache/
│   │   ├── client.py                 ← Redis client wrapper (typed get/set/delete)
│   │   └── decorators.py             ← @cached(ttl=300, namespace="projects") decorator
│   │
│   └── storage/
│       ├── base.py                   ← StorageBackend Protocol definition
│       ├── local.py                  ← LocalStorage implementation
│       └── s3.py                     ← S3Storage stub (same interface)
│
├── alembic/
│   ├── env.py                        ← Configured for async SQLAlchemy
│   └── versions/                     ← Generated migration files (commit these!)
│
├── tests/
│   ├── conftest.py                   ← Core fixtures: db_session, async_client, auth_headers
│   ├── factories/                    ← factory_boy: UserFactory, TaskFactory, etc.
│   ├── unit/                         ← Isolated service/repo tests (mocked dependencies)
│   └── integration/                  ← Full HTTP route tests with real DB
│
├── scripts/
│   └── seed.py                       ← Populates dev data (run once after migrations)
│
├── docker-compose.yml                ← postgres + redis + app + celery-worker + celery-beat
├── Dockerfile
├── pyproject.toml                    ← uv deps, ruff config, pytest config, mypy config
├── .env.example                      ← Template — copy to .env.dev or .env.test
├── .env.dev                          ← Development environment (git-ignored)
└── .env.test                         ← Test environment (git-ignored)
```

---

## 📚 Development Phases

> Each phase has a **detailed reference doc** in `docs/` with full requirements, acceptance criteria, and API surface.
> Click the link below each phase heading for the complete spec.

| Phase | Detailed Doc |
|-------|-------------|
| 1 — Foundation & Config | [phase_1_foundation.md](./phase_1_foundation.md) |
| 2 — Database Layer | [phase_2_database.md](./phase_2_database.md) |
| 3 — Authentication | [phase_3_auth.md](./phase_3_auth.md) |
| 4 — Pydantic v2 Deep Dive | [phase_4_pydantic.md](./phase_4_pydantic.md) |
| 5 — Core CRUD + Repository | [phase_5_crud.md](./phase_5_crud.md) |
| 6 — RBAC & Tenant Security | [phase_6_rbac.md](./phase_6_rbac.md) |
| 7 — Background Tasks | [phase_7_background_tasks.md](./phase_7_background_tasks.md) |
| 8 — File Uploads | [phase_8_file_uploads.md](./phase_8_file_uploads.md) |
| 9 — WebSockets | [phase_9_websockets.md](./phase_9_websockets.md) |
| 10 — Caching & Rate Limiting | [phase_10_caching.md](./phase_10_caching.md) |
| 11 — Testing Strategy | *coming soon* |
| 12 — Observability | *coming soon* |
| 13 — Production Polish | *coming soon* |

---

### 🟦 Phase 0 — Python Async Mental Model

> **Start here. Before any FastAPI code.**
> This is the #1 source of production bugs for Python backend developers.

#### Concepts to Internalize

- **The event loop**: a single-threaded loop that runs coroutines; only one thing runs at a time
- **`async def`**: defines a coroutine — it does NOT run automatically
- **`await`**: yields control back to the event loop; lets other coroutines run while waiting for I/O
- **Blocking the loop**: calling `time.sleep()` or any CPU-heavy sync code inside `async def` freezes ALL requests
- **`asyncio.gather()`**: runs multiple coroutines concurrently (not in parallel — still single-threaded)
- **Concurrency vs Parallelism**: async is concurrent (interleaved); multiprocessing is parallel (simultaneous)

#### Mental Model Diagram

```
Event Loop
│
├── Request A arrives → starts DB query → awaits → yields control
│                                                    ↓
├── Request B arrives → starts DB query → awaits → yields control
│                                                    ↓
├── Request A's DB result ready → resumes → returns response
└── Request B's DB result ready → resumes → returns response

Total time: ~1 DB query duration (not 2x)
```

#### Starter Exercise

Write this script and measure the time difference:

```python
import asyncio, httpx, time

URLS = ["https://httpbin.org/delay/1"] * 5

async def fetch_concurrent():
    async with httpx.AsyncClient() as client:
        return await asyncio.gather(*[client.get(url) for url in URLS])

async def fetch_sequential():
    async with httpx.AsyncClient() as client:
        return [await client.get(url) for url in URLS]

start = time.time(); asyncio.run(fetch_concurrent()); print(f"Concurrent: {time.time()-start:.1f}s")
start = time.time(); asyncio.run(fetch_sequential()); print(f"Sequential: {time.time()-start:.1f}s")
```

---

#### 📍 STOP POINT 0.A — Async Check

> Answer these before moving to Phase 1. No looking.

- [ ] What happens if you call `time.sleep(5)` inside an `async def` FastAPI route?
- [ ] What is the difference between `await asyncio.sleep(1)` and `time.sleep(1)` in FastAPI?
- [ ] You have two independent DB queries. How do you run them concurrently?
- [ ] Does `async def` make your function automatically fast? Explain why or why not.

> Can't answer all 4? Read the Python asyncio docs before continuing.

---

### 🟦 Phase 1 — Foundation & Config

#### Concepts
Project bootstrapping · Pydantic settings · App factory · Lifespan events · CORS · Error envelope

#### Checklist

- [ ] Install `uv`, create project: `uv init taskflow-api && uv add fastapi "uvicorn[standard]" pydantic-settings`
- [ ] Scaffold full directory structure (create all `__init__.py` files)
- [ ] Configure `core/config.py`:
  - `model_config = SettingsConfigDict(env_file=".env.dev", env_file_encoding="utf-8")`
  - Fields: `DATABASE_URL`, `REDIS_URL`, `SECRET_KEY`, `DEBUG: bool`, `ENVIRONMENT: Literal["dev","test","prod"]`
  - Settings are **validated at startup** — misconfiguration fails fast, not silently
- [ ] Create `main.py` with `@asynccontextmanager lifespan(app)`:
  - Startup: connect DB, connect Redis, log "Application started"
  - Shutdown: close DB pool, close Redis
  - WHY lifespan: replaces deprecated `@app.on_event("startup")`
- [ ] Add `CORSMiddleware` — specify allowed origins (never `*` in production)
- [ ] Define global exception handlers in `core/exceptions.py`:
  - `HTTPException` → error envelope JSON
  - `RequestValidationError` → field-level errors with location info
  - `Exception` catch-all → `500` response, log full traceback server-side, return NOTHING to client
- [ ] Add `GET /health` → `{"status": "ok", "timestamp": "..."}`
- [ ] Setup `docker-compose.yml` with `postgres:16`, `redis:7-alpine`, `app` services
- [ ] Verify: `docker-compose up`, open `http://localhost:8000/docs`

---

#### 📍 STOP POINT 1.A — Config & Structure Check

- [ ] Why does `pydantic-settings` validate settings at startup? What's the benefit?
- [ ] What is a lifespan event? Why is it better than `@app.on_event`?
- [ ] Why do we need CORS? What browser attack does it prevent?
- [ ] Why does our catch-all `Exception` handler NOT return the exception message in the response?

> 🏋️ **Mini Challenge**: Add `GET /info` returning `{"environment": "dev", "version": "0.1.0", "debug": true}` — all values from `Settings`, zero hardcoding.

---

### 🟦 Phase 2 — Database Layer

#### Concepts
SQLAlchemy 2.0 async · Mapped columns · Mixins · UUID PKs · Soft deletes · Indexes · N+1 problem · Alembic

#### Key Patterns to Implement

```python
# db/base.py — apply both mixins to EVERY model
class UUIDMixin:
    id: Mapped[UUID] = mapped_column(default=uuid4, primary_key=True)

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(default=None, index=True)
```

```python
# Define enums in model files — reuse in schemas
class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"
```

#### Checklist

- [ ] Define `UUIDMixin` and `TimestampMixin` in `db/base.py`
- [ ] Setup async engine in `db/session.py`:
  - `create_async_engine(DATABASE_URL, pool_size=10, max_overflow=20, echo=DEBUG)`
  - Understand: `pool_size` = idle connections, `max_overflow` = burst connections
- [ ] Model all 9 entities applying both mixins
- [ ] Add explicit indexes on all FKs and filter columns
- [ ] Use `back_populates` on both sides of relationships (not `backref`)
- [ ] Use `selectinload` / `joinedload` — understand the N+1 problem first
- [ ] Setup Alembic for async: `alembic init alembic`, configure `env.py` with `run_async_migrations`
- [ ] Generate first migration: `alembic revision --autogenerate -m "initial_schema"`
  - **Read the generated file** — does it match your models exactly?
- [ ] Run migration: `alembic upgrade head`
- [ ] Write `scripts/seed.py` with sample orgs, users, projects, tasks

#### Common Mistakes in This Phase

> Alembic autogenerate does NOT detect: column-level indexes, check constraints, some enum changes.
> These require manual additions to the migration file.
>
> In async SQLAlchemy, accessing a lazy relationship without loading it raises `MissingGreenlet`.
> Always use `selectinload()` in your queries instead of accessing relationships after the fact.

---

#### 📍 STOP POINT 2.A — ORM & Migrations Check

- [ ] Why UUIDs instead of auto-incrementing integers as primary keys?
- [ ] Describe the N+1 problem with a concrete example using Tasks and Comments.
- [ ] Why do we set `deleted_at` instead of running `DELETE FROM tasks WHERE id = ?`?
- [ ] What does Alembic autogenerate NOT detect? Name at least two things.

> 🏋️ **Mini Challenge**: Write an async SQLAlchemy query returning all tasks for Project X, with labels and assignee loaded — verified with zero N+1 queries. Use `echo=True` on the engine to see the SQL output.
>
> 🔁 **Discussion**: You deploy a migration to production and it breaks the app. Walk through exactly how you roll back.

---

### 🟦 Phase 3 — Authentication

#### Concepts
bcrypt · JWT claims · Access vs refresh tokens · `jti` blacklisting · FastAPI OAuth2 · `dependency_overrides`

#### JWT Claims Reference

```python
# Access token payload
{
    "sub": "user-uuid-here",      # User ID
    "org_id": "org-uuid-here",    # Injected into every query for tenant isolation
    "role": "admin",              # Used by require_role() dependency
    "iat": 1720000000,            # Issued at
    "exp": 1720003600,            # Expires at (15 min)
    "jti": "unique-token-id",     # JWT ID — used to blacklist specific tokens
    "type": "access"
}

# Refresh token payload
{
    "sub": "user-uuid-here",
    "jti": "unique-token-id",     # Stored in Redis; deleted on logout
    "exp": 1720604800,            # 7 days
    "type": "refresh"
}
```

#### Checklist

- [ ] Implement `core/security.py`:
  - `hash_password(plain: str) -> str` — passlib + bcrypt
  - `verify_password(plain: str, hashed: str) -> bool`
  - `create_access_token(user: User) -> str` — 15 min expiry
  - `create_refresh_token(user_id: UUID) -> str` — 7 day expiry, store `jti` in Redis
  - `decode_token(token: str) -> dict` — raises `401` on expiry or invalid signature
- [ ] Build auth routes: `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`
- [ ] Create `get_current_user` dependency in `api/deps.py`
- [ ] Understand `dependency_overrides` for testing:
  ```python
  # In conftest.py
  app.dependency_overrides[get_current_user] = lambda: fake_user
  ```
- [ ] Write integration tests for all 4 auth endpoints

#### Security Rules

> Never store `SECRET_KEY` in code — always from environment variable.
> Never return the actual exception message on auth failure — always generic "Invalid credentials".
> Access tokens: 15 minutes max. Refresh tokens: 7 days max.
> On logout, blacklist the refresh token `jti` in Redis with TTL = remaining token lifetime.

---

#### 📍 STOP POINT 3.A — Auth Security Check

- [ ] What is the difference between an access token and a refresh token? Why do we need both?
- [ ] What is the `jti` claim? How do we use it to implement logout (token blacklisting)?
- [ ] Someone steals your access token. What can they do? What is the maximum damage window?
- [ ] What does `dependency_overrides` do? Why is it better than `unittest.mock.patch`?

> 🏋️ **Mini Challenge**: Send an expired access token to `GET /users/me`. What error is returned by default? Now make it return `{"error": {"code": "TOKEN_EXPIRED", "message": "Token has expired"}}`. Where exactly do you add this override?
>
> ⚠️ **Security Check**: Run `grep -r "SECRET_KEY" .` — does it appear in any source file? If yes, that is a vulnerability. Fix it immediately and add it to `.gitignore`.

---

### 🟦 Phase 4 — Pydantic v2 Deep Dive

> Pydantic v2 is a full API rewrite from v1. Most tutorials online are v1.
> Copying snippets without checking the version will introduce silent bugs.

#### v1 vs v2 API — What Changed

| What you want | Pydantic v1 (outdated) | Pydantic v2 (correct) |
|---------------|------------------------|-----------------------|
| Class config | `class Config:` | `model_config = ConfigDict(...)` |
| Field validator | `@validator("field")` | `@field_validator("field")` |
| Cross-field validation | `@root_validator` | `@model_validator(mode="after")` |
| ORM compatibility | `orm_mode = True` | `from_attributes = True` |
| Serialize to dict | `.dict()` | `.model_dump()` |
| Serialize to JSON | `.json()` | `.model_dump_json()` |
| Computed property | `@property` | `@computed_field` |

#### Schema Architecture Rule

```
Request schemas  → What clients send TO the API (may have passwords, raw IDs)
Response schemas → What the API sends BACK (never include passwords, internal fields)
These are NEVER the same schema.
```

#### Checklist

- [ ] Define schema pairs for every entity: `*CreateRequest`, `*UpdateRequest`, `*Response`
- [ ] Implement Pydantic v2 validators:
  - `@field_validator("due_date")` — must be in the future
  - `@model_validator(mode="after")` — if priority is CRITICAL, description is required
  - `@computed_field` — `is_overdue: bool` derived from `due_date` and current time
- [ ] All response schemas: `model_config = ConfigDict(from_attributes=True)`
- [ ] Build generic response wrappers in `schemas/common.py`:
  - `DataResponse[T]`, `PaginatedResponse[T]`, `ErrorResponse`
- [ ] Add `json_schema_extra` examples to all schemas for Swagger UI

---

#### 📍 STOP POINT 4.A — Pydantic v2 Check

- [ ] How do you validate that `end_date` is after `start_date` in Pydantic v2?
- [ ] What does `from_attributes=True` do? Why is it needed when returning SQLAlchemy ORM objects?
- [ ] Why separate Request and Response schemas? Give a concrete example of what goes wrong if you use one schema for both.
- [ ] What does `model_dump(mode="json")` do differently from `model_dump()`?

> 🏋️ **Mini Challenge**: Create `TaskCreateRequest` that enforces: (a) title 3–100 chars, (b) due_date cannot be in the past, (c) if `priority == "CRITICAL"`, `description` is mandatory. Write a pytest test verifying all three validations reject invalid input.

---

### 🟦 Phase 5 — Core CRUD + Repository Pattern

#### Concepts
Repository pattern · Service layer · DI chains · Pagination · Filtering · Sorting · DB transactions

#### Repository Base Contract

```python
class BaseRepository[ModelT]:
    def __init__(self, session: AsyncSession): ...

    async def get_by_id(self, id: UUID, org_id: UUID) -> ModelT | None: ...
    async def list(self, org_id: UUID, filters: FilterParams) -> list[ModelT]: ...
    async def create(self, data: dict) -> ModelT: ...
    async def update(self, id: UUID, data: dict) -> ModelT: ...
    async def soft_delete(self, id: UUID) -> None: ...  # sets deleted_at = now()
```

**Rule**: Every query in every repository MUST filter by `org_id` AND exclude `deleted_at IS NOT NULL`.

#### Checklist

- [ ] Implement `BaseRepository[T]` with generic CRUD in `repositories/base.py`
- [ ] Implement `TaskRepository`, `ProjectRepository`, `UserRepository`
  - All queries: `WHERE org_id = :org_id AND deleted_at IS NULL`
- [ ] Implement services with constructor injection:
  - `TaskService.create_task()` — validates project membership, dispatches background task
  - `TaskService.assign_task()` — validates assignee is a project member
- [ ] Wire all task routes:
  - `GET    /tasks` — list with pagination + filters
  - `POST   /tasks` — create
  - `GET    /tasks/{id}` — get by ID
  - `PATCH  /tasks/{id}` — partial update
  - `DELETE /tasks/{id}` — soft delete
- [ ] Implement pagination: `?limit=20&offset=0` → returns `PaginatedResponse[TaskResponse]`
- [ ] Implement filters: `?status=in_progress&priority=high&assignee_id=...&due_before=2024-12-31`
- [ ] Implement sorting: `?sort_by=due_date&order=asc`
- [ ] DB transactions: `async with session.begin():` — auto-commits, auto-rolls back on exception

---

#### 📍 STOP POINT 5.A — Architecture Check

- [ ] What is the single responsibility of a Repository? What does it NOT do?
- [ ] Trace where `org_id` comes from all the way from the JWT claim into the SQL query.
- [ ] Write out the exact SQL that `soft_delete()` generates.
- [ ] An exception is thrown inside `async with session.begin():`. What happens to the transaction?

> 🏋️ **Mini Challenge (Hard)**: Implement cursor-based pagination using `last_id: UUID | None`. Return tasks where `id > last_id` ordered by `created_at ASC`. Why is this better than OFFSET on a table with 1 million rows?
>
> 🔁 **Discussion**: Two users call `PATCH /tasks/abc` simultaneously to assign themselves. What happens at the DB level? How do you prevent it? (Hint: optimistic locking with a `version: int` column)

---

### 🟦 Phase 6 — RBAC & Tenant Security

#### Concepts
Role-based access control · Dependency factories · Permission matrix · Guard patterns

#### Permission Matrix

| Action | viewer | member | admin |
|--------|--------|--------|-------|
| View tasks | ✅ | ✅ | ✅ |
| Create tasks | ❌ | ✅ | ✅ |
| Assign tasks | ❌ | ✅ | ✅ |
| Delete tasks | ❌ | own only | ✅ |
| Manage project members | ❌ | ❌ | ✅ |
| Invite org members | ❌ | ❌ | ✅ |

#### Dependency Factory Pattern

```python
# api/deps.py
def require_role(*roles: UserRole):
    async def check(current_user: User = Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
    return Depends(check)

# Usage in routes:
@router.delete("/{task_id}", dependencies=[require_role(UserRole.ADMIN)])
async def delete_task(...): ...
```

#### Checklist

- [ ] Define `UserRole(str, Enum): ADMIN / MEMBER / VIEWER` in `db/models/user.py`
- [ ] Build `require_role(*roles)` dependency factory in `api/deps.py`
- [ ] Build `require_project_member(project_id)` for project-scoped checks
- [ ] Apply guards to all routes per the permission matrix
- [ ] Every service method receives `org_id` from `current_user.org_id` (JWT claim)
- [ ] Write tests for EVERY permission boundary (not just happy paths)

---

#### 📍 STOP POINT 6.A — Security Audit

- [ ] Prove with a test: A valid Org B token cannot access Org A's tasks
- [ ] What HTTP status code for: (a) wrong role, (b) not a project member, (c) invalid token, (d) token expired?
- [ ] A user tampers with their JWT and changes `org_id`. What prevents this from working?
- [ ] Is `require_role()` stateless? Could FastAPI cache the result of this dependency?

> 🏋️ **Cross-tenant Test**: Create two complete tenant environments. Assert that querying Task A (Org 1) with a valid Org 2 token returns `404` — not `403`. Why `404` and not `403`?

---

### 🟦 Phase 7A — FastAPI Built-in BackgroundTasks

#### Concepts
In-process background execution · Limits · When to use vs Celery

#### Checklist

- [ ] Add `BackgroundTasks` to a route parameter:
  ```python
  async def assign_task(task_id: UUID, background_tasks: BackgroundTasks, ...):
      await task_service.assign(...)
      background_tasks.add_task(send_email_stub, assignee_email, task_title)
  ```
- [ ] Implement `send_email_stub(email: str, title: str)` — just `print()` for now

---

#### 📍 STOP POINT 7.A — BackgroundTasks Check

- [ ] What happens to a running BackgroundTask if the server process is restarted?
- [ ] Can you run 100 CPU-heavy BackgroundTasks simultaneously? What breaks?
- [ ] When is FastAPI's built-in `BackgroundTasks` sufficient? When do you need Celery?

> You should now feel the limitation of the built-in approach. That feeling is why Celery exists.

---

### 🟦 Phase 7B — Celery + Redis (Production-Grade)

#### Concepts
Distributed task queue · Message broker · Worker processes · At-least-once delivery · Retry · Beat scheduler

#### Architecture Flow

```
FastAPI Route
    │
    └── .delay() or .apply_async()
              │
              ▼
        Redis Broker (message queue)
              │
              ▼
        Celery Worker (separate process)
              │
              ├── Executes task
              ├── Retries on failure (up to max_retries)
              └── Logs result or error
```

#### Solving Async inside Celery

```python
# Celery tasks are SYNC by default.
# To call async functions inside Celery:

@celery_app.task(autoretry_for=(Exception,), max_retries=3, countdown=5)
def send_task_assignment_email(user_email: str, task_title: str):
    asyncio.run(_async_send(user_email, task_title))   # wrap async in sync

async def _async_send(email: str, title: str):
    # stub — log instead of real email
    logger.info(f"[EMAIL STUB] Sending '{title}' assignment to {email}")
```

#### Checklist

- [ ] Configure `workers/celery_app.py`: broker=Redis, result_backend=Redis
- [ ] Implement `send_task_assignment_email` task with retry logic
- [ ] Implement `create_activity_log` task — write audit entries asynchronously
- [ ] Setup Celery Beat: `expire_old_notifications` runs at midnight daily
- [ ] Add `celery-worker` and `celery-beat` services to `docker-compose.yml`
- [ ] Replace `BackgroundTasks.add_task(...)` from Phase 7A with `task.delay(...)`

---

#### 📍 STOP POINT 7.B — Celery Architecture Check

- [ ] Draw the full flow: FastAPI → `.delay()` → Redis → Celery Worker → Result store
- [ ] What is "at-least-once delivery"? What bug does it cause if your task is not idempotent?
- [ ] A Celery task fails after 3 retries. Where is the error stored? How do you inspect it?
- [ ] Why can't you directly `await` an async SQLAlchemy query inside a sync Celery task?

---

### 🟦 Phase 8 — File Uploads

#### Concepts
Multipart form data · UploadFile · Streaming response · Python Protocol · Storage abstraction

#### Storage Backend Protocol

```python
# storage/base.py
from typing import Protocol
from fastapi import UploadFile

class StorageBackend(Protocol):
    async def save(self, file: UploadFile, destination: str) -> str: ...
    async def delete(self, path: str) -> None: ...
    async def get_url(self, path: str) -> str: ...

# Inject via DI — swap backends with zero route code changes
def get_storage() -> StorageBackend:
    if settings.STORAGE_BACKEND == "s3":
        return S3Storage(bucket=settings.S3_BUCKET)
    return LocalStorage(base_path=settings.UPLOAD_DIR)
```

#### Checklist

- [ ] Define `StorageBackend` Protocol in `storage/base.py`
- [ ] Implement `LocalStorage` — saves files to `uploads/{org_id}/{task_id}/`
- [ ] Stub `S3Storage` — same interface, raises `NotImplementedError` for now
- [ ] Inject storage via `Depends(get_storage)` in attachment routes
- [ ] Build `POST /tasks/{id}/attachments`:
  - Validate file type (whitelist: images, PDF, docx, xlsx)
  - Validate file size (max 10MB — reject before reading full content)
  - Save file, create `Attachment` DB record
- [ ] Build `GET /attachments/{id}` as `StreamingResponse` — never load full file into memory
- [ ] Add `cleanup_orphaned_files` Celery task

---

#### 📍 STOP POINT 8.A — Storage Abstraction Check

- [ ] What is a Python `Protocol`? How is it different from `ABC`?
- [ ] How does swapping from `LocalStorage` to `S3Storage` work with zero route code changes?
- [ ] What is a `StreamingResponse`? Why not just return `file.read()` directly?
- [ ] What is an "orphaned file"? Give a concrete scenario where one is created.

---

### 🟦 Phase 9 — WebSockets

#### Concepts
WebSocket vs HTTP · Persistent connections · Connection manager · Broadcasting · Auth without headers

#### Why Token in Query Param?

WebSocket connections are initiated with an HTTP upgrade request.
The browser's WebSocket API does NOT support custom headers.
Therefore: pass the JWT as a query param `/ws/notifications?token=<jwt>`.
This is intentional design, not a security shortcut.

#### Connection Manager

```python
class ConnectionManager:
    def __init__(self):
        # One user may have multiple browser tabs open
        self._connections: dict[UUID, list[WebSocket]] = {}

    async def connect(self, ws: WebSocket, user_id: UUID): ...
    async def disconnect(self, ws: WebSocket, user_id: UUID): ...
    async def send_to_user(self, user_id: UUID, message: dict): ...
    async def broadcast_to_project(self, project_id: UUID, message: dict): ...
```

#### Checklist

- [ ] Implement `ConnectionManager` class (module-level singleton)
- [ ] Build `GET /ws/notifications?token={jwt}`:
  - Validate token BEFORE accepting the WS connection
  - On invalid token: `await ws.close(code=4001)`
- [ ] Wire events: task assigned → `manager.send_to_user(assignee_id, {...})`
- [ ] Handle disconnects: `try/except WebSocketDisconnect` → `manager.disconnect()`
- [ ] Write WebSocket tests with `httpx` async WS client

---

#### 📍 STOP POINT 9.A — WebSocket Check

- [ ] What is the fundamental protocol difference between HTTP and WebSocket?
- [ ] Why does WebSocket auth use a query param instead of the `Authorization` header?
- [ ] You scale to 3 app instances. User A is connected to Instance 1. A task is assigned via Instance 2. Does the notification arrive? Why not?
- [ ] How would you fix cross-instance broadcasting? What technology would you add?

> 🏋️ **Advanced Challenge**: Implement Redis Pub/Sub so WS events broadcast across all app instances. Every instance subscribes to a Redis channel; when any instance publishes an event, all instances receive it and forward to their local clients.

---

### 🟦 Phase 10 — Caching & Rate Limiting

#### Concepts
Cache-aside pattern · TTL · Cache invalidation · Redis sliding window rate limiter

#### Cache Key Strategy

```
Pattern:  {namespace}:{identifier}:{params_hash}
Examples:
  projects:org_123                   ← all projects for org
  tasks:proj_456:status=todo:p=1     ← filtered paginated task list
  user:usr_789                       ← single user profile
```

#### Checklist

- [ ] Setup Redis client wrapper in `cache/client.py` — typed `get()`, `set()`, `delete()`, `incr()`
- [ ] Implement `@cached(ttl=300, namespace="projects")` decorator
- [ ] Apply to: `GET /projects`, `GET /labels` (read-heavy, rarely mutated)
- [ ] Implement cache invalidation on mutation:
  - `PATCH /projects/{id}` → `cache.delete(f"projects:{org_id}")`
  - `DELETE /labels/{id}` → `cache.delete(f"labels:{org_id}")`
- [ ] Implement rate limiting middleware:
  - Sliding window: 100 req/min per user
  - Redis key: `ratelimit:{user_id}`, TTL: 60s
  - On exceed: `429 Too Many Requests` with `Retry-After: 30` header
- [ ] Verify with `redis-cli MONITOR`

---

#### 📍 STOP POINT 10.A — Caching Strategy Check

- [ ] Describe the cache-aside pattern step by step. What are the alternatives?
- [ ] What is a cache stampede? Give a scenario. How do you prevent it?
- [ ] You cache `GET /projects` for 5 minutes. A project is renamed at minute 3. Who sees stale data? For how long?
- [ ] Why is cache invalidation "one of the two hard problems in CS"? Give a real example.

> 🏋️ **Mini Challenge**: Implement `cache_or_compute(key, ttl, fn)` async helper. Check cache → if miss, call `fn()`, store result, return. If hit, return cached value.

---

### 🟦 Phase 11 — Testing Strategy

> Testing happens throughout all phases. This phase is about systematic coverage and testing philosophy.

#### Test Pyramid

```
              ┌───────────────┐
              │  E2E / Manual │ (small — expensive, slow)
           ┌──┴───────────────┴──┐
           │  Integration Tests  │ (medium — full HTTP cycle)
        ┌──┴─────────────────────┴──┐
        │        Unit Tests          │ (large — services, repos, fast)
        └────────────────────────────┘
```

#### Core conftest.py Pattern

```python
@pytest_asyncio.fixture
async def db_session():
    async with engine.begin() as conn:
        async with AsyncSession(conn) as session:
            yield session
            await conn.rollback()   # NEVER commits — test isolation guaranteed

@pytest.fixture
def async_client(db_session):
    app.dependency_overrides[get_db] = lambda: db_session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
```

#### Checklist

- [ ] Configure `conftest.py` with fixtures above
- [ ] Setup `factory_boy`: `UserFactory`, `OrganizationFactory`, `ProjectFactory`, `TaskFactory`
- [ ] Write unit tests: all service methods with mocked repositories
- [ ] Write integration tests: full HTTP cycle for all API routes
- [ ] Run: `pytest --cov=app --cov-report=html` → open `htmlcov/index.html`
- [ ] Achieve ≥80% overall, ≥95% in `services/` and `repositories/`

---

#### 📍 STOP POINT 11.A — Testing Philosophy Check

- [ ] Why do we rollback DB transactions after each test instead of truncating tables?
- [ ] What is `dependency_overrides`? Why is it more reliable than `unittest.mock.patch`?
- [ ] What is the practical difference between a unit test and an integration test?
- [ ] You have 80% test coverage. What does that NOT guarantee?

> 🔁 **Discussion**: A PR doubles coverage from 40% to 80% by only adding happy path tests. Is that good coverage? What makes edge case tests more valuable?

---

### 🟦 Phase 12 — Observability

#### Concepts
Structured logging · Correlation IDs · Health vs readiness probes · Prometheus metrics

#### What Every Log Line Must Have

```json
{
  "event": "task_created",
  "request_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "user_id": "user-uuid",
  "org_id": "org-uuid",
  "duration_ms": 42,
  "status_code": 201,
  "path": "/api/v1/tasks",
  "method": "POST",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Health vs Readiness

| Endpoint | Question It Answers | Returns |
|----------|--------------------|---------| 
| `GET /health` | Is the process alive? | `200` always, immediately |
| `GET /ready` | Can it serve traffic? | `200` if DB + Redis OK, `503` if not |

#### Checklist

- [ ] Add `structlog` with JSON renderer
- [ ] Create request logging middleware:
  - Generate `request_id` UUID at request start
  - Log: method, path, status_code, duration_ms, user_id (if available)
- [ ] Build `GET /health` — responds immediately with `{"status": "ok"}`
- [ ] Build `GET /ready` — runs `SELECT 1` on DB and `PING` on Redis; returns `503` if either fails
- [ ] Add `prometheus-fastapi-instrumentator` — exposes `GET /metrics`

---

#### 📍 STOP POINT 12.A — Observability Check

- [ ] When does a liveness probe fail vs a readiness probe? Why are they separate?
- [ ] Without `request_id`, how do you trace one user's request across 10 log lines?
- [ ] Your app has 100 req/s. How do you find the slowest 1% of requests?
- [ ] List 3 metrics that should trigger a PagerDuty alert. What thresholds would you set?

---

### 🟦 Phase 13 — Production Polish

#### Concepts
Security headers · OpenAPI docs · Graceful shutdown · Final smoke test

#### Checklist

- [ ] Add security headers middleware:
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `X-XSS-Protection: 1; mode=block`
  - `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- [ ] Configure OpenAPI: title, description, version, contact, license, tags with descriptions
- [ ] Add `json_schema_extra` examples to all Pydantic schemas (shows in Swagger UI)
- [ ] Mark deprecated routes with `deprecated=True` on the route decorator
- [ ] Configure graceful shutdown (`uvicorn --graceful-timeout 30`)
- [ ] Write `README.md`:
  - One paragraph project description
  - Quick start: 3 commands (clone → `docker-compose up` → visit `/docs`)
  - Link to this guide
- [ ] Final smoke test: `docker-compose up --build` → full user journey in Swagger UI

---

## 🗺️ Learning Milestone Map

```
Phase 0  → You understand async Python. You won't accidentally block the event loop.
Phase 1  → App boots. Settings load from env. Errors return clean JSON. CORS works.
Phase 2  → Schema exists. Migrations run. Data persists across restarts.
Phase 3  → Users register, login. Protected routes reject unauthenticated requests.
Phase 4  → All request validation works. All responses are correctly typed and shaped.
Phase 5  → Full CRUD with filtering, sorting, pagination. Layered architecture solid.
Phase 6  → Permission enforcement is airtight. Cross-tenant access is impossible.
Phase 7A → Simple background tasks work. You feel their limitations.
Phase 7B → Celery workers running. Tasks retry on failure. Scheduled jobs configured.
Phase 8  → Files upload, validate, and stream back. Storage backend is swappable.
Phase 9  → Real-time notifications via WebSocket. Disconnects handled gracefully.
Phase 10 → Cache reduces DB load on hot paths. Rate limiting prevents API abuse.
Phase 11 → 80%+ coverage. Tests are maintainable. Safe to refactor.
Phase 12 → Every request is traceable. Health probes work. Metrics exported.
Phase 13 → Production-ready. Documented. Secure. Smoke tested.
```

---

## 🧠 Architecture Decision Log

| Decision | Alternative | Why This Choice |
|----------|-------------|-----------------|
| `uv` for packaging | pip, poetry | 10-100x faster; simpler lockfile; industry momentum |
| `authlib` for JWT | `python-jose` | python-jose unmaintained since 2022; security risk |
| PostgreSQL | SQLite | Real constraints; async driver; JSON columns; FK enforcement |
| UUID primary keys | Integer auto-increment | No ID enumeration attacks; safe for distributed systems |
| Soft deletes | Hard deletes | Audit trail requirement; referential integrity; recoverable |
| Separate Request/Response schemas | One schema | Response must never expose passwords, internal system fields |
| `dependency_overrides` in tests | `unittest.mock.patch` | FastAPI-idiomatic; tests real DI graph; no import magic |
| `factory_boy` for fixtures | Raw dicts | Maintainable at scale; avoids fixture explosion; relational |
| `selectinload` for relationships | `lazy="select"` | Avoids N+1; works in async context; better for 1-to-many |
| Redis sliding window rate limiting | Fixed window | More accurate; native Redis operations; no race conditions |
| Cursor pagination (advanced) | OFFSET | OFFSET is O(n); breaks on large tables; cursor is O(log n) |
| `structlog` for logging | stdlib `logging` | Structured JSON; context binding; async-friendly |

---

## 🚨 Common Mistakes & Fixes

| Mistake | Symptom | Fix |
|---------|---------|-----|
| `time.sleep()` in async route | All requests freeze during sleep | Use `await asyncio.sleep()` |
| Returning ORM model from route | Pydantic serialization error | `TaskResponse.model_validate(orm_obj)` |
| `backref` in SQLAlchemy 2.0 | Deprecation warning or error | Use `back_populates` on both model sides |
| Accessing relationship without load | `MissingGreenlet` error in async | Add `selectinload(Task.labels)` to the query |
| Hardcoded `SECRET_KEY` in source | Security vulnerability | Move to `.env`, load via Settings |
| Missing `org_id` filter in query | Cross-tenant data leak | Every repo query: `WHERE org_id = :org_id` |
| `@app.on_event("startup")` | Deprecation warning | Use `@asynccontextmanager lifespan(app)` |
| Pydantic v1 `@validator` | `PydanticUserError` with v2 | Replace with `@field_validator` |
| Committing session inside repo | Hard to test; breaks UoW | Let session context manager handle commit/rollback |
| WS `Authorization` header | Connection fails in browser | Use `?token=<jwt>` query param |

---

## 📖 Key References

- [FastAPI Official Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy 2.0 Async Guide](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Pydantic v2 Migration Guide](https://docs.pydantic.dev/latest/migration/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/en/latest/)
- [authlib JWT Guide](https://docs.authlib.org/en/latest/jose/jwt.html)
- [Celery Documentation](https://docs.celeryq.dev/en/stable/)
- [pytest-asyncio](https://pytest-asyncio.readthedocs.io/en/latest/)
- [structlog](https://www.structlog.org/en/stable/)
- [uv Documentation](https://docs.astral.sh/uv/)

*Last updated: Phase 0 — in progress*
*Update the Progress Tracker table above as you complete each phase.*

---

## ⏭️ Next Recommended Topics / Learning Path

Based on the development guide and application building journey covered here, proceed to:

1. **[Python Architecture Reference Suite](python_architecture/README.md)**  
   *Why Next:* Deepen your understanding of CPython internals, typing, WSGI/ASGI execution models, and data structures.
2. **[Software Design Patterns Suite](design_patterns/README.md)**  
   *Why Next:* Learn how to structure scalable services using Creational, Structural, Behavioral, and SOLID patterns.
3. **[Python OOP LLD Challenges Suite](lld_challenges/00_problem_statements.md)**  
   *Why Next:* Practice solving real-world Low-Level Design interview problems from Easy to Medium level.

