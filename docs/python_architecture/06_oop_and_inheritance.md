# Object-Oriented Programming & Inheritance in Python

> **Related Document:** For an in-depth breakdown of the Four Pillars of OOP (Encapsulation, Abstraction, Inheritance, Polymorphism) and SOLID Principles in Python, see [08. Object-Oriented Programming (OOP) Principles](08_oop_principles.md).

## Overview
This document provides a comprehensive, technically precise reference for Python's object-oriented programming model: class construction, attribute resolution, all inheritance patterns, method resolution order (MRO), abstract base classes, and protocol-based structural typing. Every concept is grounded with code examples drawn from real-world patterns found in frameworks like FastAPI, SQLAlchemy, and Pydantic.

---

## 1. Everything is an Object

In Python, **everything** is an object — integers, strings, functions, classes, modules, even `None`. Every object has:
- An **identity** (`id(obj)` — memory address in CPython).
- A **type** (`type(obj)` — the class that created it).
- A **value** (the data it holds).

```
                     object (root of all classes)
                        │
       ┌────────────────┼────────────────┐
       │                │                │
      int             str             type
    (42)           ("hello")        (metaclass)
                                       │
                                   User (class)
                                       │
                                   user1 (instance)
```

```python
>>> type(42)
<class 'int'>
>>> type(int)
<class 'type'>
>>> type(type)
<class 'type'>      # type is its own metaclass (bootstrap)
>>> isinstance(42, object)
True                # Everything inherits from object
```

---

## 2. Class Anatomy: Attributes, Methods & Access Levels

### Class Definition & `__init__`
```python
class User:
    # Class attribute (shared across ALL instances)
    default_role = "member"

    def __init__(self, email: str, name: str):
        # Instance attributes (unique per instance)
        self.email = email
        self.name = name
        self._org_id = None        # Convention: "protected" (internal use)
        self.__password_hash = ""  # Name-mangled: "private" (see below)
```

### Access Level Conventions (No Enforcement)

Python has **no access modifiers** (`public`, `private`, `protected` keywords). Instead it relies on naming conventions and name mangling:

| Convention | Syntax | Behavior |
| :--- | :--- | :--- |
| **Public** | `self.email` | Fully accessible from anywhere. |
| **Protected** | `self._org_id` | Convention only. Signals "internal use". Not enforced. |
| **Private (Name Mangled)** | `self.__password_hash` | Python renames to `_User__password_hash` at compile time. Prevents **accidental** access from subclasses — but can still be accessed via mangled name. |

```python
user = User("a@b.com", "Alice")
user.email              # ✅ Public access
user._org_id            # ✅ Works (convention, not enforced)
user.__password_hash    # ❌ AttributeError!
user._User__password_hash  # ✅ Name-mangled access (still reachable)
```

### Method Types

```python
class User:
    active_count = 0

    def __init__(self, email: str):
        self.email = email
        User.active_count += 1

    # 1. Instance Method: Receives `self` (the instance)
    def greet(self) -> str:
        return f"Hello, {self.email}"

    # 2. Class Method: Receives `cls` (the class itself)
    #    Used for alternative constructors (factory methods)
    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(email=data["email"])

    # 3. Static Method: Receives neither `self` nor `cls`
    #    Pure utility function namespaced under the class
    @staticmethod
    def validate_email(email: str) -> bool:
        return "@" in email
```

| Decorator | First Argument | Can Access Instance? | Can Access Class? | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| (none) | `self` | ✅ | ✅ (via `self.__class__`) | Normal behavior methods |
| `@classmethod` | `cls` | ❌ | ✅ | Factory constructors, class-level state |
| `@staticmethod` | (none) | ❌ | ❌ | Pure utility functions |

---

## 3. Properties: Computed Attributes via Descriptors

`@property` converts a method into a computed read-only (or read-write) attribute, backed by the Descriptor Protocol (`__get__`, `__set__`).

```python
class Circle:
    def __init__(self, radius: float):
        self._radius = radius

    @property
    def radius(self) -> float:
        """Getter: computed read access."""
        return self._radius

    @radius.setter
    def radius(self, value: float):
        """Setter: validation on write."""
        if value < 0:
            raise ValueError("Radius cannot be negative")
        self._radius = value

    @property
    def area(self) -> float:
        """Read-only computed property (no setter defined)."""
        import math
        return math.pi * self._radius ** 2

c = Circle(5)
c.radius        # 5.0 (calls getter)
c.radius = 10   # (calls setter with validation)
c.area          # 314.159... (computed on access)
c.area = 100    # ❌ AttributeError: can't set (no setter defined)
```

---

## 4. Inheritance Patterns

### 4.1 Single Inheritance
A child class inherits all attributes and methods from one parent class, and can override or extend them.

```python
class BaseModel:
    def __init__(self, id: int):
        self.id = id

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.id})"

class User(BaseModel):
    def __init__(self, id: int, email: str):
        super().__init__(id)    # Delegates to parent's __init__
        self.email = email

    def __repr__(self) -> str:
        return f"User(id={self.id}, email={self.email})"
```

### 4.2 Multi-Level Inheritance
A chain of classes inheriting from each other. `super()` walks up the chain via MRO.

```python
class Entity:
    def save(self):
        print("Entity.save()")

class TimestampedEntity(Entity):
    def save(self):
        self.updated_at = "now"
        super().save()  # Calls Entity.save()

class User(TimestampedEntity):
    def save(self):
        self.validate()
        super().save()  # Calls TimestampedEntity.save()
```

Call chain for `User().save()`:
```
User.save() ──► TimestampedEntity.save() ──► Entity.save()
```

### 4.3 Multiple Inheritance & Mixins
Python supports inheriting from multiple parent classes simultaneously. **Mixins** are small, focused classes designed to be composed into other classes.

```python
class UUIDMixin:
    """Mixin: Adds a UUID primary key."""
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

    id: str = "uuid4()"

class TimestampMixin:
    """Mixin: Adds created_at and updated_at fields."""
    created_at: str = "now()"
    updated_at: str = "now()"

class SoftDeleteMixin:
    """Mixin: Adds soft-delete capability."""
    deleted_at: str | None = None

    def soft_delete(self):
        self.deleted_at = "now()"

class User(UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """Composes 3 mixins into a single model."""
    def __init__(self, email: str):
        self.email = email
```

```
User.__mro__:
User ──► UUIDMixin ──► TimestampMixin ──► SoftDeleteMixin ──► object
```

---

## 5. Method Resolution Order (MRO) & The Diamond Problem

### The Diamond Problem
When two parent classes inherit from a common ancestor, which version of a shared method should the child class use?

```
        object
          │
       Entity
        / \
       /   \
  Saveable  Auditable
       \   /
        \ /
       User
```

### C3 Linearization Algorithm
Python resolves the diamond problem using the **C3 Linearization** algorithm (introduced in Python 2.3). It guarantees:
1. **Children come before parents**.
2. **Left-to-right ordering** of parents in the class definition is preserved.
3. **A class appears only once** in the MRO chain.

```python
class Entity:
    def action(self):
        print("Entity.action")

class Saveable(Entity):
    def action(self):
        print("Saveable.action")
        super().action()

class Auditable(Entity):
    def action(self):
        print("Auditable.action")
        super().action()

class User(Saveable, Auditable):
    def action(self):
        print("User.action")
        super().action()
```

```python
>>> User.__mro__
(User, Saveable, Auditable, Entity, object)

>>> User().action()
# Output:
# User.action
# Saveable.action
# Auditable.action
# Entity.action        <-- Called only ONCE (not twice!)
```

### `super()` Under the Hood
`super()` does **not** call the immediate parent class. It calls the **next class in the MRO chain**. This is why cooperative multiple inheritance works: each `super()` call forwards to the next class in the linearized MRO, ensuring every class in the chain is called exactly once.

---

## 6. Abstract Base Classes (ABCs) & Interface Contracts

ABCs enforce that subclasses implement required methods. Any subclass that fails to implement an `@abstractmethod` cannot be instantiated.

```python
from abc import ABC, abstractmethod

class PaymentGateway(ABC):
    """Abstract contract: all payment gateways must implement these."""

    @abstractmethod
    def charge(self, amount: float) -> dict:
        """Process a payment charge."""
        ...

    @abstractmethod
    def refund(self, transaction_id: str) -> dict:
        """Process a refund."""
        ...

    def log_transaction(self, data: dict):
        """Concrete method: shared across all implementations."""
        print(f"Transaction logged: {data}")


class StripeGateway(PaymentGateway):
    def charge(self, amount: float) -> dict:
        return {"provider": "stripe", "amount": amount, "status": "charged"}

    def refund(self, transaction_id: str) -> dict:
        return {"provider": "stripe", "tx": transaction_id, "status": "refunded"}


# gateway = PaymentGateway()       # ❌ TypeError: Can't instantiate abstract class
gateway = StripeGateway()           # ✅ All abstract methods implemented
gateway.charge(99.99)
gateway.log_transaction({"id": 1})  # ✅ Inherited concrete method
```

---

## 7. Protocol Classes: Structural (Duck) Typing

Python 3.8+ introduced `Protocol` (PEP 544) for **structural subtyping** — a class satisfies a Protocol if it has the required methods/attributes, without explicitly inheriting from it.

This is Python's formalization of **duck typing**: *"If it walks like a duck and quacks like a duck, it's a duck."*

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Renderable(Protocol):
    def render(self) -> str:
        ...

# No inheritance from Renderable required!
class HTMLPage:
    def render(self) -> str:
        return "<html>Hello</html>"

class JSONResponse:
    def render(self) -> str:
        return '{"message": "hello"}'

class DatabaseRow:
    pass  # No render() method

def display(item: Renderable) -> None:
    print(item.render())

display(HTMLPage())      # ✅ Has render() — satisfies Protocol
display(JSONResponse())  # ✅ Has render() — satisfies Protocol
# display(DatabaseRow()) # ❌ Mypy error: DatabaseRow missing render()

isinstance(HTMLPage(), Renderable)    # True  (runtime check via @runtime_checkable)
isinstance(DatabaseRow(), Renderable) # False
```

### ABC vs Protocol: When to Use Each

| Feature | ABC (`abc.ABC`) | Protocol (`typing.Protocol`) |
| :--- | :--- | :--- |
| **Subtyping Style** | Nominal (must explicitly inherit) | Structural (duck typing) |
| **Registration** | `class Stripe(PaymentGateway)` | No inheritance required |
| **Runtime Check** | `isinstance(obj, ABC)` always works | Requires `@runtime_checkable` decorator |
| **Best For** | Internal hierarchies you control | Third-party integrations, plugin interfaces |

---

## 8. Composition Over Inheritance

Excessive inheritance hierarchies create tightly coupled, brittle code. Modern Python favors **composition**: injecting dependencies as constructor arguments rather than inheriting behavior.

```python
# ❌ INHERITANCE APPROACH (Tightly coupled)
class PostgresUserRepository(BaseRepository, CacheMixin, AuditMixin):
    ...

# ✅ COMPOSITION APPROACH (Loosely coupled, testable)
class UserService:
    def __init__(
        self,
        repository: UserRepository,   # Injected dependency
        cache: CacheClient,            # Injected dependency
        audit_logger: AuditLogger,     # Injected dependency
    ):
        self.repository = repository
        self.cache = cache
        self.audit_logger = audit_logger

    async def get_user(self, user_id: str) -> User:
        cached = await self.cache.get(user_id)
        if cached:
            return cached
        user = await self.repository.find_by_id(user_id)
        await self.cache.set(user_id, user)
        await self.audit_logger.log("user_accessed", user_id)
        return user
```

### When to Use Inheritance vs Composition

| Use **Inheritance** When | Use **Composition** When |
| :--- | :--- |
| True "is-a" relationship (`Dog is an Animal`) | "has-a" or "uses-a" relationship (`Car has an Engine`) |
| Sharing implementation across a controlled hierarchy | Combining independent behaviors from multiple sources |
| Defining abstract contracts (ABCs) | Building testable, injectable service layers |
| Framework base classes (SQLAlchemy `Base`, Pydantic `BaseModel`) | Application business logic and service orchestration |

---

## 9. `__slots__`: Memory-Optimized Classes

By default, Python objects store instance attributes in a `__dict__` dictionary (hash table). For classes with many instances (millions of data points), this wastes memory.

`__slots__` replaces `__dict__` with a fixed-size C-level struct, reducing per-instance memory by 40-60%.

```python
class PointDefault:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
# Each instance: ~152 bytes (includes __dict__ hash table overhead)

class PointSlotted:
    __slots__ = ("x", "y")

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
# Each instance: ~56 bytes (no __dict__, fixed C struct)
```

**Trade-off**: Classes with `__slots__` cannot have dynamically added attributes (`point.z = 3` raises `AttributeError`).

---

## 10. Dataclasses: Boilerplate-Free Data Containers

`@dataclass` (PEP 557) auto-generates `__init__`, `__repr__`, `__eq__`, and optionally `__hash__` from class attribute annotations.

```python
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Task:
    title: str
    assignee: str
    priority: int = 1
    tags: list[str] = field(default_factory=list)  # Avoids mutable default trap!
    created_at: datetime = field(default_factory=datetime.utcnow)

# Auto-generated __init__, __repr__, __eq__:
task = Task(title="Fix bug", assignee="Alice")
print(task)
# Task(title='Fix bug', assignee='Alice', priority=1, tags=[], created_at=...)

# Frozen (Immutable) Dataclass:
@dataclass(frozen=True)
class Config:
    db_url: str
    debug: bool = False
    # config.debug = True  ──►  ❌ FrozenInstanceError
```

### Dataclass vs Pydantic BaseModel

| Feature | `@dataclass` | Pydantic `BaseModel` |
| :--- | :--- | :--- |
| **Validation** | No runtime validation | Full type coercion & validation |
| **Serialization** | Manual (`asdict()`) | Built-in `.model_dump()`, `.model_dump_json()` |
| **Performance** | Faster construction (no validation) | Slower construction (validates every field) |
| **Best For** | Internal data containers, DTOs | API request/response schemas, config parsing |

---

## 💡 Summary Reference Table

| Concept | Key Mechanism | Interview Signal |
| :--- | :--- | :--- |
| **Name Mangling** | `__attr` → `_ClassName__attr` | Python has no true private — only convention. |
| **`@classmethod`** | Receives `cls`, enables factory constructors | Alternative constructors (`User.from_dict()`). |
| **`@property`** | Descriptor-backed computed attributes | Encapsulation with validation on set. |
| **MRO (C3 Linearization)** | `ClassName.__mro__` | Resolves diamond problem; `super()` follows MRO, not parent. |
| **ABC** | `@abstractmethod` prevents instantiation | Enforces interface contracts in class hierarchies. |
| **Protocol** | Structural subtyping (duck typing) | No inheritance required; ideal for plugin interfaces. |
| **Composition** | Constructor dependency injection | Preferred over deep inheritance for testability. |
| **`__slots__`** | Fixed C struct replaces `__dict__` | 40-60% memory reduction for high-instance-count classes. |
| **`@dataclass`** | Auto-generates `__init__`, `__repr__`, `__eq__` | Boilerplate-free data containers; use `field(default_factory=...)` for mutables. |

---

## ⏭️ Next Recommended Topics / Learning Path

Based on CPython class construction, MRO, and inheritance mechanics covered here, proceed to:

1. **[08. Object-Oriented Programming (OOP) Principles](08_oop_principles.md)**  
   *Why Next:* Master the 4 Pillars of OOP (Encapsulation, Abstraction, Inheritance, Polymorphism) and Composition vs Inheritance.
2. **[Design Patterns: SOLID Principles](../design_patterns/06_solid_principles.md)**  
   *Why Next:* Apply class inheritance and protocols to build SOLID-compliant systems.
3. **[Design Patterns: Creational Patterns](../design_patterns/02_creational_patterns.md)**  
   *Why Next:* Learn how Factory and Singleton patterns utilize class inheritance and metaclasses.

