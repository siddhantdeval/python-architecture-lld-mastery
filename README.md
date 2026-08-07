# TaskFlow API

A high-performance, asynchronous, multi-tenant Task & Project Management REST API built with **FastAPI**, **SQLAlchemy 2.0 (asyncio)**, **PostgreSQL**, **Redis**, and **Alembic**.

---

## 🚀 Features & Architecture

- **Asynchronous Stack**: Built end-to-end with async Python using FastAPI and `asyncpg`.
- **Multi-Tenant Architecture**: Organization-level multi-tenancy with tenant isolation fields (`org_id`).
- **SQLAlchemy 2.0 ORM**: 
  - Consistent **UUID v4** primary keys (`UUIDMixin`).
  - **Timestamp & Soft-Delete Mixin** (`created_at`, `updated_at`, `deleted_at`).
  - Native PostgreSQL enum types (`UserRole`, `OrgRole`, `ProjectRole`, `TaskStatus`, `TaskPriority`).
  - Performance-optimized explicit database indexes on foreign keys and filter columns.
- **Async Alembic Migrations**: Full DDL version control with transactional downgrade capabilities.
- **Optimized Queries**: Relationship preloading using `selectinload` to prevent N+1 query overhead.
- **Containerized Infrastructure**: Docker Compose setup for PostgreSQL 16, Redis 7, and FastAPI.

---

## 🛠️ Technology Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Language** | Python 3.9+ / 3.12 | Modern type-hinted Python with `asyncio` |
| **Framework** | FastAPI | High-performance ASGI framework for building APIs |
| **ORM** | SQLAlchemy 2.0 (AsyncIO) | Type-safe asynchronous object-relational mapping |
| **Database Driver** | `asyncpg` | Fast, non-blocking PostgreSQL driver |
| **Database** | PostgreSQL 16 | Relational DB engine with JSONB & native Enum support |
| **Cache / Broker** | Redis 7 | In-memory key-value store for session/token cache |
| **Migrations** | Alembic | Database schema versioning and DDL migrations |
| **Package Manager** | `uv` | Extremely fast Cargo-based Python package manager |
| **Containerization** | Docker & Docker Compose | Multi-container environment orchestration |

---

## 🗄️ Domain Data Model (Phase 2)

The database schema models 9 primary entities plus join tables:

```
Organizations ──< OrgMemberships >── Users ──< ProjectMembers >── Projects
      │                                │                                │
      ├──< Labels >──< TaskLabels >────┼──────────< Tasks >─────────────┘
      │                                │               │
      └────────────────────────────────┼──────< ActivityLogs
                                       ├──────< Comments
                                       ├──────< Attachments
                                       └──────< Notifications
```

1. **`organizations`**: Multi-tenant organizations (`name`, `slug`).
2. **`org_memberships`**: User ↔ Organization join table with roles (`OWNER`, `ADMIN`, `MEMBER`).
3. **`users`**: User accounts with authentication credentials, system roles (`ADMIN`, `MEMBER`, `VIEWER`), and organization link.
4. **`projects`**: Projects created within an organization (`name`, `description`, `key`).
5. **`project_members`**: User ↔ Project join table with project-level roles (`LEAD`, `MEMBER`, `VIEWER`).
6. **`tasks`**: Work items tracking `status` (`TODO`, `IN_PROGRESS`, `DONE`, `CANCELLED`), `priority` (`LOW`, `MEDIUM`, `HIGH`, `URGENT`), assignees, reporters, due dates, and hour estimates.
7. **`comments`**: Text discussions attached to tasks.
8. **`labels`**: Categorization tags with custom color codes per organization.
9. **`task_labels`**: Task ↔ Label join table.
10. **`attachments`**: File metadata associated with tasks.
11. **`notifications`**: User notification queue with read timestamps.
12. **`activity_logs`**: Audit log tracking actions, entity IDs, and JSON change diffs.

---

## 📂 Detailed File Structure & Developer Hints

Below is a detailed guide to every key file in the codebase, along with developer hints, architectural notes, and best practices:

```
python-basic-crud/
│
├── app/                              # Main application package
│   ├── main.py                       # Application entry point & factory
│   │
│   ├── core/                         # Core infrastructure & configuration
│   │   ├── config.py                 # Pydantic environment configuration
│   │   └── exceptions.py             # Global exception handlers & error formatters
│   │
│   └── db/                           # Database layer
│       ├── base.py                   # Declarative base & reusable ORM mixins
│       ├── session.py                # Async engine & DB session dependency
│       │
│       └── models/                   # SQLAlchemy 2.0 ORM models (Phase 2)
│           ├── __init__.py           # Model re-exporter for Alembic discovery
│           ├── user.py               # User entity & UserRole enum
│           ├── organization.py       # Organization & OrgMembership entities
│           ├── project.py            # Project & ProjectMember entities
│           ├── task.py               # Task entity with TaskStatus & TaskPriority
│           ├── comment.py            # Task discussion comments
│           ├── label.py              # Categorization labels & TaskLabel join table
│           ├── attachment.py         # Task file attachments metadata
│           ├── notification.py       # User notification queue
│           └── activity_log.py       # Entity audit trail & JSON diffs
│
├── alembic/                          # Alembic database migration directory
│   ├── env.py                        # Async engine configuration runner for migrations
│   ├── script.py.mako                # Template file for autogenerated revisions
│   └── versions/                     # Migration revision scripts
│       └── 2026_08_04_0000-0001_initial_schema.py  # Initial DDL migration revision
│
├── docs/                             # Documentation reference specifications
│   ├── DEVELOPMENT_GUIDE.md          # Comprehensive architectural development guide
│   ├── phase_1_foundation.md         # Phase 1 requirements & checklist
│   └── phase_2_database.md           # Phase 2 database schema specifications
│
├── scripts/                          # Utility & verification scripts
│   ├── seed.py                       # Development database seeder
│   └── verify_n1.py                  # N+1 query preloading test script
│
├── .env.dev                          # Local development environment configuration
├── alembic.ini                       # Alembic CLI configuration file
├── docker-compose.yml                # Docker Compose multi-service specification
├── Dockerfile                        # Multi-stage container build file using uv
├── pyproject.toml                    # Dependencies & project configuration
└── README.md                         # Project documentation
```

### Detailed File Guide & Hints

#### 🟢 Core Infrastructure Files

* **`app/main.py`**
  * **Role**: Application entry point initializing FastAPI instance, lifespan events, CORS, and root health check routes (`GET /`, `GET /health`).
  * **💡 Developer Hint**: Add middleware and global exception handlers here before mounting API v1 routers.

* **`app/core/config.py`**
  * **Role**: Loads application settings from `.env.dev` using `pydantic-settings`.
  * **💡 Developer Hint**: Change `DATABASE_URL` host from `db:5432` to `localhost:5432` when running Python scripts locally outside Docker containers.

* **`app/core/exceptions.py`**
  * **Role**: Implements global exception handlers returning structured JSON error responses with consistent status codes.
  * **💡 Developer Hint**: Avoid leaking raw SQL or system tracebacks in production error responses.

#### 🔵 Database Layer Files

* **`app/db/base.py`**
  * **Role**: Declares SQLAlchemy `Base` (`DeclarativeBase`), `UUIDMixin` (UUID v4 primary key `id`), and `TimestampMixin` (`created_at`, `updated_at`, `deleted_at`).
  * **💡 Developer Hint**: Include `from __future__ import annotations` at the top to support Python 3.9 type annotations safely.

* **`app/db/session.py`**
  * **Role**: Configures `create_async_engine`, connection pooling (`pool_size=10`), `AsyncSessionLocal`, and `get_db()` dependency generator.
  * **💡 Developer Hint**: `expire_on_commit=False` is set on `AsyncSessionLocal` to prevent `MissingGreenlet` errors when accessing object attributes after a commit.

#### 🟣 ORM Domain Model Files (`app/db/models/`)

* **`app/db/models/__init__.py`**
  * **Role**: Re-exports all 9 domain entities and join tables (`Base`, `User`, `Organization`, `Project`, `Task`, `Comment`, `Label`, `Attachment`, `Notification`, `ActivityLog`).
  * **💡 Developer Hint**: Alembic's `target_metadata` imports this file in `env.py` to detect table changes during `alembic revision --autogenerate`.

* **`app/db/models/user.py`**
  * **Role**: User account entity with `UserRole` enum (`ADMIN`, `MEMBER`, `VIEWER`), password hash, and active flags.
  * **💡 Developer Hint**: Imports related models inside `if TYPE_CHECKING:` to prevent runtime circular import loops (`ImportError`).

* **`app/db/models/organization.py`**
  * **Role**: Multi-tenant Organization entity and `OrgMembership` join model with `OrgRole` (`OWNER`, `ADMIN`, `MEMBER`).
  * **💡 Developer Hint**: Cascade deletes (`cascade="all, delete-orphan"`) are configured on `memberships` so deleting an organization cleans up join records.

* **`app/db/models/project.py`**
  * **Role**: Project entity and `ProjectMember` join model with `ProjectRole` (`LEAD`, `MEMBER`, `VIEWER`).
  * **💡 Developer Hint**: Uses `key` (e.g. `API` or `WEB`) for short project key identifiers.

* **`app/db/models/task.py`**
  * **Role**: Work item entity with `TaskStatus` (`TODO`, `IN_PROGRESS`, `DONE`, `CANCELLED`) and `TaskPriority` (`LOW`, `MEDIUM`, `HIGH`, `URGENT`) PostgreSQL enums.
  * **💡 Developer Hint**: Has explicit database indexes on `status`, `project_id`, `assignee_id`, `org_id`, and `deleted_at` for high-throughput filtering.

* **`app/db/models/comment.py`**
  * **Role**: Comment entity for task discussions storing `body`, `task_id`, and `author_id`.
  * **💡 Developer Hint**: Linked bidirectionally with `User` (`author`) and `Task` (`task`) using `back_populates`.

* **`app/db/models/label.py`**
  * **Role**: Organization label entity (`name`, `color`) and `TaskLabel` join model.
  * **💡 Developer Hint**: Many-to-many relationship with `Task` using `secondary="task_labels"`.

* **`app/db/models/attachment.py`**
  * **Role**: File attachment metadata entity (`filename`, `path`, `content_type`, `size`).
  * **💡 Developer Hint**: Uses `BigInteger` for `size` to support large file size tracking up to gigabytes.

* **`app/db/models/notification.py`**
  * **Role**: Notification message queue entity with nullable `read_at` timestamp.
  * **💡 Developer Hint**: `read_at IS NULL` indicates an unread notification.

* **`app/db/models/activity_log.py`**
  * **Role**: Audit logging entity capturing actions, target `entity_id`, and a PostgreSQL `JSONB` column (`changes`).
  * **💡 Developer Hint**: `JSONB` allows querying nested change diffs directly using PostgreSQL JSON operators.

#### 🟡 Alembic Migration Files (`alembic/`)

* **`alembic/env.py`**
  * **Role**: Executes async migrations using `async_engine_from_config` and `run_async_migrations()`.
  * **💡 Developer Hint**: Loads `DATABASE_URL` dynamically from `app.core.config.settings`.

* **`alembic/versions/2026_08_04_0000-0001_initial_schema.py`**
  * **Role**: Autogenerated migration revision creating all 12 database tables and 5 PostgreSQL enum types.
  * **💡 Developer Hint**: Always inspect generated revision files before executing `alembic upgrade head`.

#### 🟠 Developer & Verification Scripts (`scripts/`)

* **`scripts/seed.py`**
  * **Role**: Populates development sample data (2 Orgs, 3 Users, 2 Projects, 5 Tasks, 3 Labels, 2 Comments).
  * **💡 Developer Hint**: Run `docker compose exec app .venv/bin/python scripts/seed.py` after running fresh migrations.

* **`scripts/verify_n1.py`**
  * **Role**: Verification script demonstrating zero N+1 queries using `selectinload` for preloading relationships.
  * **💡 Developer Hint**: Run this script to verify SQL engine output and ensure relationship preloading works.

---

## 🏁 Quick Start Guide

### Prerequisites
- [Docker](https://www.docker.com/) & Docker Compose
- [uv](https://github.com/astral-sh/uv) (Python package installer and virtualenv manager)

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/python-basic-crud.git
cd python-basic-crud
```

### 2. Environment Configuration
Create environment file `.env.dev` (or copy from `.env.example`):
```env
PROJECT_NAME="TaskFlow API"
ENVIRONMENT=dev
DEBUG=true
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/taskflow
REDIS_URL=redis://redis:6379/0
SECRET_KEY=supersecretkeyhere
```

### 3. Build & Start Docker Services
```bash
docker compose up -d --build
```
This starts:
- **`taskflow_db`**: PostgreSQL container on port `5432`
- **`taskflow_redis`**: Redis container on port `6379`
- **`taskflow_app`**: FastAPI app container on port `8000`

---

## 🔄 Database Migrations & Seeding

### Run Alembic Migrations
To create all database tables, enum types, and indexes:
```bash
docker compose exec app .venv/bin/alembic upgrade head
```

### Rollback Migration (Optional)
To test downgrading:
```bash
docker compose exec app .venv/bin/alembic downgrade -1
```

### Populate Seed Data
To insert initial sample data (2 Orgs, 3 Users, 2 Projects, 5 Tasks, 3 Labels, 2 Comments):
```bash
docker compose exec app .venv/bin/python scripts/seed.py
```

### Run N+1 Query Verification
To run SQL query preloading checks:
```bash
docker compose exec app .venv/bin/python scripts/verify_n1.py
```

---

## 📖 Interactive API Documentation

Once the container is running, access Swagger UI and OpenAPI documentation at:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## 📝 License

This project is open source and available under the [MIT License](LICENSE).
