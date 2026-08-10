# Domain-Driven Design (DDD) & Clean Architecture in Python

> **Related Documents:**
> - [07. Database Access & ORM Patterns](07_database_and_orm_patterns.md)
> - [06. SOLID Principles in Python](06_solid_principles.md)

---

## Overview

Domain-Driven Design (DDD) and Clean Architecture (Ports and Adapters / Hexagonal Architecture) structure Python backend systems around domain models rather than database schemas or web frameworks.

---

## 1. Core DDD Building Blocks

```
                      +----------------------------------+
                      |         Bounded Context          |
                      +----------------------------------+
                      | - Entities (Identity + Mutability)|
                      | - Value Objects (Immutable)      |
                      | - Aggregates (Consistency Root)  |
                      +----------------+-----------------+
```

- **Entities:** Objects defined by identity (e.g. `User(id="u123")`).
- **Value Objects:** Immutable objects defined by attributes (e.g. `Money(amount=10.0, currency="USD")`).
- **Aggregates:** Cluster of domain objects treated as a single data modification boundary (e.g. `Order` holding `OrderLine` items).

---

## 2. Ports and Adapters (Hexagonal Architecture)

```
[HTTP Request] ──► Controller ──► [PORT: Service Interface] ──► Domain Model
                                             │
                                  [PORT: Repository]
                                             │
                                 [ADAPTER: SQLAlchemy]
```

- **Ports:** Abstract `Protocol` interfaces defining application requirements.
- **Adapters:** Concrete implementations (e.g., SQLAlchemy Postgres Repo, SendGrid Email Sender).

---

## ⏭️ Next Recommended Topics / Learning Path

1. **[06. SOLID Principles in Python Context](06_solid_principles.md)**  
   *Why Next:* See how Dependency Inversion (DIP) powers Ports & Adapters.
2. **[LLD Challenge 5: Ride-Sharing Dispatch Engine](../lld_challenges/00_problem_statements.md#challenge-5-ride-sharing-dispatch--dynamic-fare-calculation-engine)**  
   *Why Next:* Practice building rich domain entities and aggregate roots in an LLD interview setting.
