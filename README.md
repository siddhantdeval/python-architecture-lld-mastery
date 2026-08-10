# 🚀 TaskFlow API: Python Architecture, Design Patterns & LLD Suite

> A production-grade asynchronous multi-tenant REST API built with **FastAPI**, **SQLAlchemy 2.0 (asyncio)**, **PostgreSQL 16**, **Redis 7**, **Authlib JWT**, and **Docker Compose** — paired with a comprehensive senior-level reference suite covering **CPython Internals**, **GoF & SOLID Design Patterns**, and **5 Executable Low-Level Design (LLD) Challenges**.

---

## 📌 Repository Overview

This repository is structured as a dual-purpose enterprise engineering showcase and learning platform:

1. **⚡ Enterprise Production Backend (`app/`):** Asynchronous multi-tenant backend architecture featuring JWT authentication, RBAC, custom security middleware, Alembic migrations, Redis caching, structured logging, and unit tests (`pytest`).
2. **🐍 Python Architecture Reference (`docs/python_architecture/`):** CPython execution pipeline, AST, Bytecode compilation, GIL mechanics, Reference Counting & Cyclic GC, PEP 563 typing, WSGI/ASGI execution models, and Concurrency (`threading`/`asyncio`/`multiprocessing`).
3. **🎨 Design Patterns & SOLID Suite (`docs/design_patterns/`):** Deep-dive guides for Creational, Structural, Behavioral patterns, Dependency Injection (`Depends()`), SOLID principles in Python, Database Access patterns, and Domain-Driven Design (DDD / Clean Architecture).
4. **🧩 Executable 5-Tier LLD Challenge Suite (`docs/lld_challenges/`):** Real-world Low-Level Design interview problems, text-editor submission templates, and 5 runnable standalone Python reference solutions with automated assertion test suites.

---

## 🛠️ Technology Stack

| Layer | Technology | Key Capabilities |
| :--- | :--- | :--- |
| **Language** | Python 3.11+ / 3.12 | Type-hinted Python with `asyncio` and `from __future__ import annotations` |
| **Framework** | FastAPI | High-throughput ASGI web framework |
| **Database ORM** | SQLAlchemy 2.0 (AsyncIO) | Type-safe async ORM with `selectinload` N+1 query prevention |
| **DB Driver & Engine** | `asyncpg` + PostgreSQL 16 | Non-blocking PostgreSQL driver with UUID v4 & JSONB support |
| **Security & Auth** | `authlib` + `passlib` (bcrypt) | JWT token creation/validation, password hashing, RBAC dependencies |
| **Cache & In-Memory** | Redis 7 | Async session cache, rate-limiting store, and pub/sub broker |
| **Package Manager** | `uv` | Ultra-fast Cargo-powered Python dependency manager |
| **Migrations** | Alembic | Async DDL schema versioning and migration scripts |
| **Containerization** | Docker & Docker Compose | Multi-container orchestration (`app`, `db`, `redis`) |
| **Testing** | `pytest` + `pytest-asyncio` | Async test fixtures and API route integration tests |

---

## 📚 Complete Architectural & LLD Reference Suite

```
docs/
├── python_architecture/                           [CPython & Language Mechanics]
│   ├── 01_execution_engine_and_bytecode.md        [AST, Lexing, PVM, __pycache__, GC]
│   ├── 02_typing_and_annotations.md               [PEP 563, typing.get_type_hints()]
│   ├── 03_wsgi_asgi_and_asyncio.md                [Event loops, uvloop, threadpool offloading]
│   ├── 04_nodejs_to_python_mental_model.md        [Node.js vs Python concurrency mapping]
│   ├── 05_advanced_python_concepts.md             [Dunders, Decorators, Generators, Descriptors]
│   ├── 06_oop_and_inheritance.md                  [MRO, C3 Linearization, __slots__, @dataclass]
│   ├── 07_builtin_data_types.md                   [Mutability, Hashability, Complexity cheat sheet]
│   ├── 08_oop_principles.md                       [4 Pillars of OOP & Composition vs Inheritance]
│   └── 09_concurrency_multithreading_and_asyncio.md [GIL, Threads, Processes, Lock safety]
│
├── design_patterns/                               [GoF Patterns & Software Architecture]
│   ├── 01_design_principles_and_tradeoffs.md      [Pattern classification & over-engineering rules]
│   ├── 02_creational_patterns.md                  [Factory, Abstract Factory, Singleton, Builder]
│   ├── 03_structural_patterns.md                  [Adapter, Decorator, Facade, Repository, Proxy]
│   ├── 04_behavioral_patterns.md                  [Strategy, Observer, Command, State, Chain of Resp]
│   ├── 05_dependency_injection.md                 [DIP vs IoC vs DI, FastAPI Depends()]
│   ├── 06_solid_principles.md                     [SRP, OCP, LSP, ISP, DIP in Python]
│   ├── 07_database_and_orm_patterns.md            [Repository, Unit of Work, N+1 query fixes]
│   └── 08_ddd_and_clean_architecture.md           [Entities, Aggregates, Ports and Adapters]
│
└── lld_challenges/                                [5-Tier LLD Practice Suite]
    ├── 00_problem_statements.md                   [Full problem specs Level 1 to 5]
    ├── submission_template.md                     [IDE / Text-Editor Interview Format]
    └── solutions/
        ├── 01_rate_limiter_solution.md            [Challenge 1: Token Bucket & Sliding Window]
        ├── 02_payment_router_solution.py          [Challenge 2: Multi-Acquirer Gateway Executable]
        ├── 02_payment_router_solution.md          [Challenge 2: Payment Router Interview Doc]
        ├── 03_notification_engine_solution.py      [Challenge 3: Observer & Decorator Executable]
        ├── 03_notification_engine_solution.md      [Challenge 3: Notification Engine Interview Doc]
        ├── 04_lru_cache_solution.py               [Challenge 4: $O(1)$ Doubly-Linked List Cache Executable]
        ├── 04_lru_cache_solution.md               [Challenge 4: LRU Cache Interview Doc]
        ├── 05_ride_sharing_engine_solution.py     [Challenge 5: State Machine & Pricing Executable]
        └── 05_ride_sharing_engine_solution.md     [Challenge 5: Ride Sharing Interview Doc]
```

---

## 🧩 5-Tier Low-Level Design (LLD) Challenge Progression

| Challenge # | Problem Title | Level | Core OOP Concepts Tested | Design Patterns Used | Reference Files |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Challenge 1** | **In-Memory API Rate Limiter** | Level 1 (Easy) | `abc.ABC`, Encapsulation, Dunder `__call__`, Time math | Strategy Pattern, Factory Pattern | [Doc](docs/lld_challenges/solutions/01_rate_limiter_solution.md) |
| **Challenge 2** | **Multi-Acquirer Payment Router** | Level 2 (Easy-Med) | Exception Hierarchy (`GatewayUnavailableException`), `@dataclass(frozen=True)` | Strategy Pattern, Chain of Fallback | [Code](docs/lld_challenges/solutions/02_payment_router_solution.py) \| [Doc](docs/lld_challenges/solutions/02_payment_router_solution.md) |
| **Challenge 3** | **Pluggable Notification Engine** | Level 3 (Medium) | Decoupled event delivery, Template Method | Observer Pattern, Decorator Pattern | [Code](docs/lld_challenges/solutions/03_notification_engine_solution.py) \| [Doc](docs/lld_challenges/solutions/03_notification_engine_solution.md) |
| **Challenge 4** | **Multi-Tiered LRU Cache with TTL** | Level 4 (Medium) | Custom Doubly-Linked List `Node`, Container Dunders (`__getitem__`, `__setitem__`), Thread Safety | Adapter Pattern, Strategy Pattern | [Code](docs/lld_challenges/solutions/04_lru_cache_solution.py) \| [Doc](docs/lld_challenges/solutions/04_lru_cache_solution.md) |
| **Challenge 5** | **Ride-Sharing Dispatch & Pricing** | Level 5 (Med-Hard) | State Machine (`TripState`), Rich Domain Entities (`Trip`, `Driver`), Spatial distance | State Pattern, Strategy Pattern | [Code](docs/lld_challenges/solutions/05_ride_sharing_engine_solution.py) \| [Doc](docs/lld_challenges/solutions/05_ride_sharing_engine_solution.md) |

---

## 🏁 Quick Start Guide

### Prerequisites
- [Docker](https://www.docker.com/) & Docker Compose
- [uv](https://github.com/astral-sh/uv) (Python package installer and virtualenv manager)

### 1. Clone & Environment Setup
```bash
git clone https://github.com/your-username/python-architecture-lld-mastery.git
cd python-architecture-lld-mastery

# Create environment file from example
cp .env.example .env.dev
```

### 2. Build & Start Docker Infrastructure
```bash
docker compose up -d --build
```
This starts:
- **`taskflow_db`**: PostgreSQL 16 on port `5432`
- **`taskflow_redis`**: Redis 7 on port `6379`
- **`taskflow_app`**: FastAPI app on port `8000`

### 3. Run Database Migrations & Seed Sample Data
```bash
# Run Alembic migrations
docker compose exec app .venv/bin/alembic upgrade head

# Seed initial development data
docker compose exec app .venv/bin/python scripts/seed.py
```

### 4. Run Test Suites

#### A. Run FastAPI Application Unit & Integration Tests
```bash
docker compose exec app .venv/bin/pytest
```

#### B. Run All Executable LLD Challenge Test Suites
```bash
python3 docs/lld_challenges/solutions/02_payment_router_solution.py
python3 docs/lld_challenges/solutions/03_notification_engine_solution.py
python3 docs/lld_challenges/solutions/04_lru_cache_solution.py
python3 docs/lld_challenges/solutions/05_ride_sharing_engine_solution.py
```

---

## 📖 Interactive API Documentation

Once containers are running, visit:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## 📝 License

This repository is open source and available under the [MIT License](LICENSE).
