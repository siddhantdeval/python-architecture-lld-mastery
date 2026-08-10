# Software Design Patterns & Architectural Principles in Python

This directory contains comprehensive, technical documentation covering software design principles, pattern categories (Creational, Structural, Behavioral), Dependency Injection, SOLID principles, and real-world Python implementation patterns.

---

## 📚 Document Index

1. [01. Design Principles, Trade-Offs & Avoiding Over-Engineering](01_design_principles_and_tradeoffs.md)
   - Pattern classification framework (Creational, Structural, Behavioral).
   - SOLID principles applied to modern Python/FastAPI backend architectures.
   - Core trade-off matrices: Flexibility vs Complexity, Loose Coupling vs Maintainability.
   - The 5-question Over-Engineering evaluation checklist.

2. [02. Creational Design Patterns](02_creational_patterns.md)
   - **Factory Method**: Function/class factories for dynamic type creation.
   - **Abstract Factory**: Creating families of related objects (multi-database providers).
   - **Singleton**: Module-level singletons vs Metaclass singletons vs global state traps.
   - **Builder**: Fluent object construction with validation steps.
   - **Prototype**: Object cloning via Python's `copy` module.

3. [03. Structural Design Patterns](03_structural_patterns.md)
   - **Adapter**: Bridging incompatible interfaces and 3rd-party SDKs via `typing.Protocol`.
   - **Decorator**: GoF structural decorator composition vs Python `@decorator` syntax.
   - **Facade**: Unifying complex multi-service subsystems into a clean API.
   - **Repository & Unit of Work**: Data access layer isolation in SQLAlchemy/FastAPI.
   - **Proxy**: Caching proxy, lazy initialization, and access control wrappers.

4. [04. Behavioral Design Patterns](04_behavioral_patterns.md)
   - **Strategy**: Simplifying GoF strategy using first-class functions & lambdas.
   - **Observer / Event Bus**: Async event-driven pub/sub architecture.
   - **Command**: Encapsulating operations as objects with execute/undo history.
   - **State**: Task state machines (`TODO` $\rightarrow$ `IN_PROGRESS` $\rightarrow$ `COMPLETED`).
   - **Chain of Responsibility**: Request processing pipelines and ASGI middleware.

5. [05. Dependency Injection (DI) & Inversion of Control (IoC)](05_dependency_injection.md)
   - DIP (Principle) vs IoC (Architecture) vs DI (Implementation Pattern).
   - Forms of DI: Constructor, Method, and Property Injection.
   - FastAPI `Depends()` sub-graph resolution & generator resource cleanup (`yield`).
   - Lifecycle Scopes: Transient, Request-Scoped (`AsyncSession`), and Singleton pools.
   - Fast unit testing via `dependency_overrides` vs Service Locator anti-pattern.

6. [06. SOLID Principles in Python Context](06_solid_principles.md)
   - **Single Responsibility (SRP)**: Refactoring God objects into Schemas, Services, Repositories, Routers.
   - **Open/Closed (OCP)**: Replacing `if/elif` chains with `typing.Protocol` polymorphism.
   - **Liskov Substitution (LSP)**: Fulfilling base class behavioral contracts without exceptions.
   - **Interface Segregation (ISP)**: Small single-purpose protocols vs fat ABC interfaces.
   - **Dependency Inversion (DIP)**: Depending on abstractions via `__init__` constructor injection.
   - *(Note: For the 4 Pillars of OOP & Composition vs Inheritance, see [08. OOP Principles](../python_architecture/08_oop_principles.md))*

7. [07. Database Access & ORM Patterns](07_database_and_orm_patterns.md)
   - Repository Pattern, Unit of Work Pattern, Identity Map.
   - Resolving N+1 Query problems with `selectinload` vs `joinedload`.

8. [08. Domain-Driven Design & Clean Architecture](08_ddd_and_clean_architecture.md)
   - Entities vs Value Objects vs Aggregates.
   - Ports and Adapters (Hexagonal Architecture) in Python backends.

---

## 🌳 Pattern Selection Decision Tree

```
Need to create objects?
  ├── Need dynamic instance selection based on string/type? ──► Factory Method
  ├── Need to create families of related products?          ──► Abstract Factory
  ├── Need multi-step assembly with validation?              ──► Builder
  └── Need exactly ONE instance shared across app?           ──► Module-Level Singleton

Need to combine objects / adapt interfaces?
  ├── Need to connect incompatible 3rd-party SDK?            ──► Adapter
  ├── Need to simplify 4+ complex subsystems into 1 call?    ──► Facade
  ├── Need to isolate DB queries from business logic?        ──► Repository & Unit of Work
  └── Need lazy loading or caching in front of heavy calls?  ──► Proxy

Need to coordinate algorithm execution / communication?
  ├── Need interchangeable algorithms at runtime?           ──► Strategy (Function)
  ├── Need 1-to-many async notification on events?           ──► Observer / Event Bus
  ├── Need sequential processing pipeline (middleware)?      ──► Chain of Responsibility
  └── Need task state transition enforcement?                ──► State Pattern

Need to manage dependencies & resources?
  └── Need to decouple class from concrete drivers?         ──► Dependency Injection (Constructor / Depends)
```

---

## 🛡️ Anti-Patterns & Over-Engineering Guardrails

1. **Avoid Class-itis**: Do not create a class hierarchy if a plain Python function or dictionary suffices. Functions are first-class objects in Python.
2. **Beware of Fake Interfaces**: Do not create Abstract Base Classes (`ABC`) if you only ever have **one** implementation. Use `typing.Protocol` when structural typing is needed.
3. **Module Singleton Rule**: Prefer Python's native module import caching (`sys.modules`) over complex Singleton metaclasses or global locks.
4. **Avoid Service Locator Anti-Pattern**: Inject dependencies explicitly via constructor parameters or FastAPI `Depends()`, rather than fetching them from a global registry inside business classes.
5. **Rule of Three**: Write simple, concrete code first. Introduce a design pattern only after at least **3 distinct use cases** emerge.
