# Object-Oriented Programming (OOP) Principles in Python

> **Related Document:** For class anatomy, MRO (C3 Linearization), descriptors, `__slots__`, and `@dataclass` memory optimizations, see [06. Object-Oriented Programming & Inheritance](06_oop_and_inheritance.md).

---

## Overview

Object-Oriented Programming (OOP) is a programming paradigm based on the concept of "objects" that contain data (attributes) and code (methods). While Python is dynamically typed and supports multiple paradigms (procedural, functional, object-oriented), its data model is inherently object-oriented—**everything in Python is an object**.

This document covers the **Four Pillars of OOP** (Encapsulation, Abstraction, Inheritance, Polymorphism) and the **SOLID Principles** specifically tailored to Python's dynamic nature, duck-typing philosophy, and modern type system (`abc.ABC`, `typing.Protocol`).

---

## 🏛️ The Four Pillars of OOP

```
                               ┌────────────────────────────────┐
                               │   The 4 Pillars of Python OOP  │
                               └───────────────┬────────────────┘
                                               │
       ┌───────────────────────┬───────────────┴───────────────┬───────────────────────┐
       ▼                       ▼                               ▼                       ▼
┌───────────────┐       ┌───────────────┐               ┌───────────────┐       ┌───────────────┐
│ Encapsulation │       │  Abstraction  │               │  Inheritance  │       │ Polymorphism  │
│  Data Hiding  │       │ Interfaces &  │               │ Code Reuse &  │       │ Duck Typing & │
│ & `@property` │       │ ABCs/Protocol │               │ Class Trees   │       │ Dynamic Dispatch│
└───────────────┘       └───────────────┘               └───────────────┘       └───────────────┘
```

---

## 1. Encapsulation: Hiding Internal State & Data Protection

### Concept Definition
Encapsulation is the bundling of data (attributes) and methods that operate on that data into a single unit (a class), while restricting direct external access to the internal state of the object.

### Python's Approach to Encapsulation
Unlike statically typed languages like Java or C++ which enforce access modifiers (`public`, `private`, `protected`), Python operates on the principle of **"we are all consenting adults here"**. Python does not block external code from reading or mutating private members; instead, it uses naming conventions and language descriptors.

#### Access Conventions Table
| Access Level | Syntax Pattern | Mangling Behavior | Intent / Contract |
| :--- | :--- | :--- | :--- |
| **Public** | `self.name` | None | Free public API access. |
| **Protected** | `self._balance` | None | Internal to class & subclasses. Do not touch from outside. |
| **Private** | `self.__secret_key` | Mangled to `_ClassName__secret_key` | Internal to *this class only*. Prevents subclass name collisions. |

### Idiomatic Encapsulation: `@property` Descriptors

Instead of writing explicit `get_balance()` and `set_balance(val)` getter/setter methods, Python uses the `@property` decorator to expose attributes like public variables while encapsulating validation logic behind the scenes.

```python
class BankAccount:
    def __init__(self, owner: str, initial_balance: float):
        self.owner = owner
        self._balance = initial_balance  # Protected internal state

    @property
    def balance(self) -> float:
        """Read-only balance property (Getter)."""
        return self._balance

    @balance.setter
    def balance(self, amount: float) -> None:
        """Validated balance setter."""
        if amount < 0:
            raise ValueError("Account balance cannot be negative!")
        self._balance = amount

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self._balance += amount

# Usage Example:
account = BankAccount("Alice", 100.0)
print(account.balance)     # 100.0 (Calls getter)
account.balance = 250.0    # Calls setter with validation
# account.balance = -50    ──► ❌ ValueError: Account balance cannot be negative!
```

---

## 2. Abstraction: Interface Segregation & Hiding Complexity

### Concept Definition
Abstraction hides complex implementation details behind a clean, simple, and high-level interface. Users of an abstracted object interact only with its public contract without needing to understand its underlying internal machinery.

### Python Abstraction Mechanics: ABCs vs. Protocols

Python provides two primary mechanisms for abstraction:
1. **Nominal Abstraction (`abc.ABC`):** Explicit inheritance where subclasses must implement `@abstractmethod` methods.
2. **Structural Abstraction (`typing.Protocol`):** Duck typing enforcement where classes satisfy an interface implicitly by implementing matching methods without explicit inheritance.

```python
from abc import ABC, abstractmethod
from typing import Protocol, Dict, Any

# --- Approach 1: Nominal Abstraction using ABC ---
class StorageEngine(ABC):
    @abstractmethod
    def save(self, key: str, value: Dict[str, Any]) -> bool:
        """Save data to underlying storage backend."""
        pass

    @abstractmethod
    def fetch(self, key: str) -> Dict[str, Any]:
        """Fetch data from underlying storage backend."""
        pass

class S3StorageEngine(StorageEngine):
    def save(self, key: str, value: Dict[str, Any]) -> bool:
        # Implementation details for S3 SDK upload...
        print(f"Uploading {key} to AWS S3 Bucket...")
        return True

    def fetch(self, key: str) -> Dict[str, Any]:
        return {"data": "s3_payload"}


# --- Approach 2: Structural Abstraction using Protocol ---
class Cacheable(Protocol):
    def get_cache_key(self) -> str:
        ...

class UserSession:
    # Notice: No explicit inheritance from Cacheable!
    def __init__(self, user_id: str):
        self.user_id = user_id

    def get_cache_key(self) -> str:
        return f"session:{self.user_id}"

def cache_item(item: Cacheable) -> None:
    print(f"Caching key: {item.get_cache_key()}")

cache_item(UserSession("usr_99"))  # ✅ Valid structural subtyping
```

---

## 3. Inheritance: Code Reuse & Subtyping

### Concept Definition
Inheritance allows a child class (subclass) to inherit attributes and methods from a parent class (superclass), promoting code reuse and establishing an **"Is-A"** relationship hierarchy.

### Types of Inheritance in Python
- **Single Inheritance:** Child inherits from one parent class.
- **Multiple Inheritance:** Child inherits from two or more parent classes (uses C3 Linearization / MRO for resolution).
- **Mixins:** Lightweight classes providing specific auxiliary behavior without holding instance state.

```python
class BaseEntity:
    def __init__(self, entity_id: str):
        self.entity_id = entity_id

class TimestampMixin:
    """Mixin class adding timestamp tracking behavior."""
    def get_created_timestamp(self) -> str:
        import datetime
        return datetime.datetime.utcnow().isoformat()

class Order(BaseEntity, TimestampMixin):
    """Multiple inheritance combining BaseEntity and TimestampMixin."""
    def __init__(self, order_id: str, total_amount: float):
        super().__init__(entity_id=order_id)  # Follows MRO initialization
        self.total_amount = total_amount

order = Order(order_id="ord_100", total_amount=49.99)
print(order.entity_id)              # ord_100
print(order.get_created_timestamp()) # 2026-08-11T...
```

> ⚠️ **The Inheritance Pitfall:** Deep inheritance trees create fragile code where changes to base classes break child behavior unpredictably. Always prefer **Composition over Inheritance** when building complex systems.

---

## 4. Polymorphism: Dynamic Behavior & Duck Typing

### Concept Definition
Polymorphism ("many forms") allows objects of different underlying classes to be accessed via the same uniform interface. Calling a method on a polymorphic object executes the specific implementation for that object's class.

### 1. Subtype Polymorphism (Method Overriding)
Different child classes override a parent method to provide distinct implementations.

```python
class PaymentProcessor(ABC):
    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        pass

class CreditCardProcessor(PaymentProcessor):
    def process_payment(self, amount: float) -> bool:
        print(f"Charging ${amount:.2f} via Credit Card Gateway")
        return True

class PayPalProcessor(PaymentProcessor):
    def process_payment(self, amount: float) -> bool:
        print(f"Processing ${amount:.2f} via PayPal Express Checkout")
        return True

def checkout(processor: PaymentProcessor, amount: float):
    # Polymorphic call: behavior depends on actual instance passed
    processor.process_payment(amount)

checkout(CreditCardProcessor(), 100.0)
checkout(PayPalProcessor(), 50.0)
```

### 2. Duck Typing (Dynamic Polymorphism)
Python's execution model doesn't require formal inheritance for polymorphism. As long as an object responds to a method call, Python executes it.

```python
class FileLogger:
    def log(self, message: str):
        print(f"[FILE]: {message}")

class SlackLogger:
    def log(self, message: str):
        print(f"[SLACK]: {message}")

# Neither class inherits from a common base, yet both work seamlessly:
loggers = [FileLogger(), SlackLogger()]
for logger in loggers:
    logger.log("System deployment completed.")
```

### 3. Ad-hoc Polymorphism via `@singledispatch`
Python supports function overloading based on the type of the first argument using `functools.singledispatch`.

```python
from functools import singledispatch

@singledispatch
def format_data(val) -> str:
    return f"Raw: {val}"

@format_data.register(int)
def _(val: int) -> str:
    return f"Integer: {val:,}"

@format_data.register(dict)
def _(val: dict) -> str:
    return f"JSON Keys: {list(val.keys())}"

print(format_data(1000000))        # Integer: 1,000,000
print(format_data({"a": 1, "b": 2})) # JSON Keys: ['a', 'b']
```

---

## 🛡️ SOLID Principles in Python

> **Canonical Deep-Dive Document:** For full code examples, anti-pattern violations, and Pythonic refactoring patterns for all 5 SOLID principles, see **[06. SOLID Principles in Python](../design_patterns/06_solid_principles.md)**.

While the 4 Pillars of OOP define object capabilities, the **SOLID** principles guide how to assemble classes into resilient, maintainable software architectures:

| Principle | Core Directive | Primary Python Architectural Solution |
| :--- | :--- | :--- |
| **S** - Single Responsibility | One reason to change | Separate domain models, database repositories, and HTTP controllers. |
| **O** - Open/Closed | Open for extension, closed for modification | Use Strategy Pattern and `typing.Protocol` plugin abstractions. |
| **L** - Liskov Substitution | Subtypes must be completely substitutable | Maintain parent method type contracts; avoid raising `NotImplementedError`. |
| **I** - Interface Segregation | Avoid forcing unused interface methods | Use small, targeted `Protocol` classes instead of monolithic base classes. |
| **D** - Dependency Inversion | Depend on abstractions, not concretions | Inject dependencies (`__init__`) rather than hardcoding concrete class creation. |

---

## ⚡ Composition vs. Inheritance: The Golden Rule

> **Mantra:** *"Favor Composition over Inheritance."*

- **Inheritance ("Is-A"):** Tightly couples child classes to parent implementation details.
- **Composition ("Has-A"):** Combines independent objects to build complex functionality with low coupling.

```python
# ❌ Bad Approach: Tight Coupling via Deep Inheritance
class EmailSender:
    def send_email(self, msg: str):
        pass

class UserRegistrationService(EmailSender): # Bad! UserService IS NOT an EmailSender
    def register_user(self, email: str):
        self.send_email(f"Welcome {email}")


# ✅ Good Approach: Loose Coupling via Composition & Dependency Injection
class NotificationService(Protocol):
    def send(self, recipient: str, message: str) -> None: ...

class EmailNotificationService:
    def send(self, recipient: str, message: str) -> None:
        print(f"Email sent to {recipient}: {message}")

class UserRegistrationService:
    def __init__(self, notifier: NotificationService):
        self._notifier = notifier  # Composed dependency

    def register_user(self, email: str) -> None:
        # Business logic for registration...
        self._notifier.send(email, "Welcome to the platform!")

# Easily testable with mock/stub notifiers!
service = UserRegistrationService(notifier=EmailNotificationService())
service.register_user("bob@example.com")
```

---

## 💡 Summary Comparison Table

| OOP Principle | Core Goal | Primary Python Tool / Construct | Common Pitfall |
| :--- | :--- | :--- | :--- |
| **Encapsulation** | Hide internal state & restrict mutation | `@property`, `_protected`, `__mangled` | Accessing private members via mangled names directly |
| **Abstraction** | Hide complex implementation details | `abc.ABC`, `@abstractmethod`, `typing.Protocol` | Creating overly rigid ABC hierarchies for simple tasks |
| **Inheritance** | Share common logic across related types | `class Child(Parent):`, `super()` | Deep inheritance trees causing fragile base class errors |
| **Polymorphism** | Treat different types via a shared interface | Duck Typing, Method Overriding, `@singledispatch` | Raising `AttributeError` at runtime when duck types mismatch |

---

## 🔗 Related References
- [06. Object-Oriented Programming & Inheritance](06_oop_and_inheritance.md) - Deep dive into MRO, descriptors, `__slots__`, `@dataclass`, and class internals.
- [05. Advanced Python Concepts](05_advanced_python_concepts.md) - Covers Dunder methods, Metaclasses, and Descriptors.
- [Python OOP Low-Level Design (LLD) Suite](../lld_challenges/00_problem_statements.md) - Practical real-world LLD challenges applying OOP principles.

---

## ⏭️ Next Recommended Topics / Learning Path

Based on the 4 Pillars of OOP and Composition vs Inheritance covered here, proceed to:

1. **[Design Patterns: 06. SOLID Principles in Python](../design_patterns/06_solid_principles.md)**  
   *Why Next:* Deep-dive into practical code examples and refactorings for SRP, OCP, LSP, ISP, and DIP.
2. **[Design Patterns: 03. Structural Design Patterns](../design_patterns/03_structural_patterns.md)**  
   *Why Next:* Learn how Adapter, Facade, Decorator, and Repository patterns leverage OOP composition.
3. **[Python OOP LLD Challenges Suite](../lld_challenges/00_problem_statements.md)**  
   *Why Next:* Put OOP principles into practice by designing real-world systems (Rate Limiters, Payment Routers, Caches).

