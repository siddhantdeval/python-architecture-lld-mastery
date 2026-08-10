# Database Access & ORM Patterns in Python

> **Related Documents:**
> - [03. Structural Design Patterns](03_structural_patterns.md) (Repository & Unit of Work)
> - [05. Dependency Injection](05_dependency_injection.md) (FastAPI `Depends()` with `AsyncSession`)

---

## Overview

Database access layers in enterprise Python applications must balance domain abstraction, transaction isolation, and query efficiency. This document covers the **Repository Pattern**, **Unit of Work Pattern**, **Identity Map**, and solutions to the **N+1 Query Problem** using SQLAlchemy 2.0.

---

## 1. Repository Pattern

Decouples domain business logic from ORM query execution.

```python
from typing import Protocol, Optional, List
from dataclasses import dataclass

@dataclass
class UserDomain:
    id: str
    email: str

class UserRepository(Protocol):
    async def get_by_id(self, user_id: str) -> Optional[UserDomain]: ...
    async def save(self, user: UserDomain) -> None: ...
```

---

## 2. Unit of Work (UoW) Pattern

Maintains a list of business transactions and coordinates writing changes to database atomically.

```python
class UnitOfWork(Protocol):
    users: UserRepository
    
    async def __aenter__(self) -> "UnitOfWork": ...
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None: ...
```

---

## 3. Resolving N+1 Query Problems in Async SQLAlchemy

| Loading Strategy | SQL Generated | Ideal Relational Use Case |
| :--- | :--- | :--- |
| **`selectinload`** | 2 queries using `WHERE id IN (...)` | 1-to-Many & Many-to-Many collections |
| **`joinedload`** | 1 query using `LEFT OUTER JOIN` | Many-to-1 & 1-to-1 scalar relationships |
| **`subqueryload`**| 2 queries using nested subquery | Large historical collections |

```python
# Resolving N+1 with selectinload in SQLAlchemy 2.0:
from sqlalchemy.orm import selectinload
from sqlalchemy import select

stmt = select(OrderModel).options(selectinload(OrderModel.items))
result = await session.scalars(stmt)
```

---

## ⏭️ Next Recommended Topics / Learning Path

1. **[08. Domain-Driven Design & Clean Architecture](08_ddd_and_clean_architecture.md)**  
   *Why Next:* Learn how Repositories and Unit of Work fit into Ports & Adapters Architecture.
2. **[05. Dependency Injection](05_dependency_injection.md)**  
   *Why Next:* Inject SQLAlchemy `AsyncSession` into repositories via FastAPI dependencies.
