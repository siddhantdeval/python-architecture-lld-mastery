# Dependency Injection (DI) & Inversion of Control (IoC)

## Overview
**Dependency Injection (DI)** is a creational/structural design pattern that implements **Inversion of Control (IoC)**. Instead of a class instantiating its own dependencies (like database sessions, external API clients, or configuration objects) internally, dependencies are "injected" into the class from the outside.

This document details the mechanics of Dependency Injection in Python, comparing manual constructor injection, container frameworks, FastAPI's `Depends()` sub-graph, lifecycle scopes, testing benefits, and anti-patterns.

---

## 1. Core Principles: DIP vs. IoC vs. DI

It is crucial to distinguish between these 3 related concepts:

```
┌─────────────────────────────────────────────────────────┐
│ Dependency Inversion Principle (DIP)                    │
│ "High-level modules should not depend on low-level      │
│ modules. Both should depend on abstractions." (SOLID)   │
└────────────────────────────┬────────────────────────────┘
                             │ Implemented via
                             ▼
┌─────────────────────────────────────────────────────────┐
│ Inversion of Control (IoC)                              │
│ "Don't call us, we'll call you." Control of object     │
│ creation is inverted to an external framework.          │
└────────────────────────────┬────────────────────────────┘
                             │ Executed using
                             ▼
┌─────────────────────────────────────────────────────────┐
│ Dependency Injection (DI) Pattern                       │
│ The concrete technique of passing dependent objects     │
│ as arguments into constructors/methods.                │
└─────────────────────────────────────────────────────────┘
```

---

## 2. Forms of Dependency Injection

### 1. Constructor Injection (Recommended Standard)
Dependencies are supplied through the class `__init__` method. This guarantees the object is fully configured upon creation.

```python
from typing import Protocol

# Abstraction (DIP)
class PaymentGateway(Protocol):
    async def process_charge(self, amount: float) -> bool: ...

# Dependent Class
class OrderService:
    def __init__(self, gateway: PaymentGateway):
        # Injected from outside — OrderService does NOT create the gateway!
        self.gateway = gateway

    async def checkout(self, amount: float) -> bool:
        return await self.gateway.process_charge(amount)
```

### 2. Method Injection
Dependencies are passed directly to specific method calls when needed only for a single operation.

```python
class ReportGenerator:
    def generate(self, user_id: str, db_session):
        # db_session injected into method call
        data = db_session.query(user_id)
        return f"Report: {data}"
```

### 3. Property / Setter Injection
Dependencies are assigned via setters or property attributes after object instantiation.

```python
class EmailService:
    def __init__(self):
        self.smtp_client = None  # Settable property

    def set_smtp_client(self, client):
        self.smtp_client = client
```

---

## 3. Dependency Injection in FastAPI: `Depends()` Sub-Graph

FastAPI provides a native, type-safe Dependency Injection system using `Depends()`.

### How FastAPI DI Works Under the Hood
1. **Dependency Graph Resolution**: FastAPI inspects route parameter annotations and resolves nested dependency trees before calling endpoint handlers.
2. **Resource Lifecycle Management (`yield`)**: Dependencies using `yield` automatically clean up resources (e.g. closing database sessions) after the HTTP response is sent.

```python
from typing import AsyncGenerator
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis

# 1. Low-Level Dependency: Database Session (Request-Scoped)
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session  # Handed to endpoint
        finally:
            await session.close()  # Cleanup after response!

# 2. Low-Level Dependency: Redis Client (Singleton/Pooled)
async def get_redis() -> AsyncGenerator[redis.Redis, None]:
    client = redis.Redis.from_url("redis://localhost:6379/0")
    try:
        yield client
    finally:
        await client.aclose()

# 3. High-Level Dependency: Current User Guard (Depends on get_db)
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)  # Sub-dependency injection!
) -> User:
    user = await db.get(User, decode(token).user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid user")
    return user

# 4. API Router (Endpoint receiving injected dependencies)
@app.get("/users/me")
async def read_current_user(
    current_user: User = Depends(get_current_user),
    redis_client: redis.Redis = Depends(get_redis)
):
    await redis_client.incr(f"views:{current_user.id}")
    return current_user
```

---

## 4. Dependency Lifecycle Scopes

Managing the lifetime of injected objects is critical for performance and resource safety:

| Scope | Description | Real-World Example |
| :--- | :--- | :--- |
| **Transient** | A new instance is instantiated for **every single injection**. | Helper utility classes, password hashers. |
| **Request-Scoped** | A single instance is shared across the **entire lifecycle of 1 HTTP request**, then disposed. | Database session (`AsyncSession`), Unit of Work. |
| **Singleton / Application** | A single instance is created once at app startup and shared across **all requests**. | Redis connection pool, HTTP client (`httpx.AsyncClient`), App Config. |

---

## 5. Testing Benefits: `dependency_overrides`

Without Dependency Injection, unit testing requires monkey-patching (`unittest.mock.patch`), which is fragile and pollutes global module state.

With Dependency Injection, testing becomes trivial because dependencies can be swapped with test doubles/mocks.

### Fast Unit Testing via Dependency Overrides
```python
import pytest
from httpx import AsyncClient

# Production route depends on real database
@pytest.mark.asyncio
async def test_read_current_user(client: AsyncClient, mock_db_session):
    # Swap get_db dependency with mock session for THIS test run:
    async def override_get_db():
        yield mock_db_session

    app.dependency_overrides[get_db] = override_get_db

    response = await client.get("/users/me", headers={"Authorization": "Bearer fake_token"})
    assert response.status_code == 200

    # Clean up overrides after test
    app.dependency_overrides.clear()
```

---

## 6. Anti-Pattern: Service Locator vs. Dependency Injection

### The Service Locator Trap (Hard-to-Trace Hidden Dependencies)
A **Service Locator** is a global registry where classes pull their dependencies internally.

```python
# ❌ ANTI-PATTERN: Service Locator
class ServiceRegistry:
    _services = {}
    @classmethod
    def get(cls, name): return cls._services[name]

class OrderService:
    def __init__(self):
        # HIDDEN DEPENDENCY: OrderService reaches out to global state!
        # Tightly coupled, impossible to tell what dependencies are needed from class signature.
        self.gateway = ServiceRegistry.get("payment_gateway")
```

### Why Dependency Injection is Superior
```python
# ✅ PATTERN: Dependency Injection
class OrderService:
    def __init__(self, gateway: PaymentGateway):
        # EXPLICIT DEPENDENCY: Clearly declared in __init__ signature.
        # Easy to unit test, no hidden global state.
        self.gateway = gateway
```

---

## 💡 Summary Comparison

| Aspect | Without Dependency Injection | With Dependency Injection |
| :--- | :--- | :--- |
| **Instantiation** | Class constructs `self.db = PostgresDB()` in `__init__`. | Class receives `db: DBProtocol` in `__init__`. |
| **Coupling** | High (hardcoded to specific database driver). | Low (decoupled via interfaces/protocols). |
| **Testing** | Requires monkey-patching global module imports. | Pass mock objects or use `dependency_overrides`. |
| **Maintainability** | Changing DB client requires modifying business logic. | Swap injected provider without touching business code. |

---

## ⏭️ Next Recommended Topics / Learning Path

Based on Dependency Injection and Inversion of Control covered here, proceed to:

1. **[06. SOLID Principles in Python Context](06_solid_principles.md)**  
   *Why Next:* Connect Dependency Inversion (DIP) to the full suite of SOLID architectural principles.
2. **[Python Architecture: 08. OOP Principles](../python_architecture/08_oop_principles.md)**  
   *Why Next:* Understand how composition and constructor injection satisfy object-oriented abstraction.
3. **[Python OOP LLD Challenges Suite](../lld_challenges/00_problem_statements.md)**  
   *Why Next:* Apply Dependency Injection to build modular, testable low-level system designs.

