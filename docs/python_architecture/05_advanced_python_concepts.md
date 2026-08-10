# Advanced Python Concepts & Design Patterns

## Overview
This document covers 5 high-value Python concepts essential for framework design, advanced backend engineering, and senior technical interviews: **Python Data Model (Dunder Methods)**, **Decorators**, **Generators**, **Descriptors**, and **Metaclasses**.

---

## 1. The Python Data Model & Dunder Methods

Python's object behavior is driven by special double-underscore ("dunder") methods. Overloading these methods allows custom classes to integrate natively with Python syntax operators, built-in functions, and container protocols.

```
Syntactic Expression            Dunder Method Invoked
────────────────────            ─────────────────────
obj[key]                ──►     obj.__getitem__(key)
len(obj)                ──►     obj.__len__()
x in obj                ──►     obj.__contains__(x)
obj(arg)                ──►     obj.__call__(arg)
a + b                   ──►     a.__add__(b)
str(obj) / repr(obj)    ──►     obj.__str__() / obj.__repr__()
```

### High-Value Dunder Categories

#### 1. Representation & Equality
- `__repr__`: Developer-facing string representation for debugging (e.g. `User(id=1, email='a@b.com')`).
- `__str__`: User-facing display string (e.g. `Alice Smith`).
- `__eq__` & `__hash__`: Controls object equality and allows custom objects to be used as keys in `dict` or elements in `set`.

#### 2. Callable Objects
Implementing `__call__` allows class instances to be invoked like functions:
```python
class PasswordValidator:
    def __init__(self, min_length: int):
        self.min_length = min_length

    def __call__(self, password: str) -> bool:
        return len(password) >= self.min_length

validator = PasswordValidator(min_length=8)
is_valid = validator("secret123")  # Invokes __call__!
```

---

## 2. Decorators & Higher-Order Functions

A decorator is a function that accepts another function as an argument, wraps it with additional behavior (logging, authorization, timing, caching), and returns the wrapped callable.

### Function Decorator Pattern with `@functools.wraps`
```python
import functools
import time

def time_it(func):
    @functools.wraps(func)  # Preserves func.__name__, __doc__, and signature
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        duration = time.perf_counter() - start
        print(f"{func.__name__} took {duration:.4f}s")
        return result
    return wrapper

@time_it
def compute_sum(n: int) -> int:
    return sum(range(n))
```

### Parameterized Decorators (3 Levels of Nesting)
When a decorator takes arguments (e.g. `@app.get("/users")` or `@require_role("admin")`), it requires 3 nested functions:

```python
def require_role(required_role: str):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            user = kwargs.get("current_user")
            if user.role != required_role:
                raise PermissionError("Access denied")
            return await func(*args, **kwargs)
        return wrapper
    return decorator

@require_role("admin")
async def delete_system_logs(current_user):
    ...
```

---

## 3. Generators & Memory-Efficient Data Streams

A **Generator** is a function containing the `yield` keyword. Instead of building and returning an entire list in memory, it yields values lazily one at a time.

```
List Comprehension [x for x in data]:  Allocates entire list in RAM immediately.
Generator Expression (x for x in data): Zero upfront allocation; yields on demand.
```

```python
# ❌ High RAM: Allocates 1,000,000 integers in memory (~8MB)
large_list = [x * 2 for x in range(1_000_000)]

# ✅ Ultra Low RAM: Generator object (~100 bytes)
large_gen = (x * 2 for x in range(1_000_000))
first_val = next(large_gen)  # Computes only the first item!
```

### Sub-Generator Delegation: `yield from`
`yield from` delegates part of a generator's operation to another generator, enabling clean data pipeline chaining:
```python
def read_log_files(file_paths):
    for path in file_paths:
        with open(path) as f:
            yield from f  # Streams lines directly from sub-generator
```

---

## 4. Descriptors: How `@property`, `@classmethod` & ORMs Work

The **Descriptor Protocol** is the mechanism behind `@property`, `@staticmethod`, `@classmethod`, and SQLAlchemy ORM attributes (`Mapped[...]`).

A descriptor is an object attribute that overrides default attribute access by defining any of:
- `__get__(self, instance, owner)`
- `__set__(self, instance, value)`
- `__delete__(self, instance)`

```python
class BoundedNumber:
    """Custom Descriptor enforcing min/max boundaries on attribute set."""
    def __init__(self, min_val: int, max_val: int):
        self.min_val = min_val
        self.max_val = max_val
        self.name = ""

    def __set_name__(self, owner, name):
        self.name = f"_{name}"

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return getattr(instance, self.name, self.min_val)

    def __set__(self, instance, value):
        if not (self.min_val <= value <= self.max_val):
            raise ValueError(f"Value must be between {self.min_val} and {self.max_val}")
        setattr(instance, self.name, value)

class GameCharacter:
    health = BoundedNumber(0, 100)  # Descriptor instance!

hero = GameCharacter()
hero.health = 80   # Triggers BoundedNumber.__set__()
# hero.health = 150 # Raises ValueError!
```

---

## 5. Metaclasses & Dynamic Class Construction

In Python, **classes are instances of a Metaclass**. By default, `type` is the metaclass of all Python classes.

```
Metaclass (type) ──creates──► Class Object (User) ──creates──► Class Instance (user1)
```

Metaclasses allow intercepting class creation at module import time to modify attributes, enforce design rules, or register ORM models.

### `__new__` vs `__init__` in Class Instantiation
- `__new__(cls, ...)`: Allocates and returns the raw new instance object (Static Method).
- `__init__(self, ...)`: Initializes attributes on the newly created instance.

### `__init_subclass__` (Modern Metaclass Alternative)
Introduced in PEP 487 to allow parent classes to intercept subclass creation without writing complex metaclasses:

```python
class BasePlugin:
    registry = {}

    def __init_subclass__(cls, plugin_name: str, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.registry[plugin_name] = cls  # Auto-registers subclasses!

class StripePayment(BasePlugin, plugin_name="stripe"):
    pass

class PayPalPayment(BasePlugin, plugin_name="paypal"):
    pass

# BasePlugin.registry is automatically: {'stripe': StripePayment, 'paypal': PayPalPayment}
```

---

## 💡 Summary Reference Table

| Concept | Primary Keyword / Protocol | Key Use Case |
| :--- | :--- | :--- |
| **Dunder Methods** | `__call__`, `__getitem__`, `__repr__` | Overloading native Python operators and container behavior. |
| **Decorators** | `@functools.wraps` | Cross-cutting concerns (Auth guards, timing, caching, route registration). |
| **Generators** | `yield`, `yield from`, `next()` | Memory-efficient streaming of large datasets or DB chunk reading. |
| **Descriptors** | `__get__`, `__set__`, `__set_name__` | Custom attribute access, validation, ORM field mappings (`Mapped[T]`). |
| **Metaclasses** | `type`, `__init_subclass__` | Dynamic class creation, auto-registration, and ORM model discovery. |

---

## ⏭️ Next Recommended Topics / Learning Path

Based on the advanced data model concepts, descriptors, and metaclasses covered here, proceed to:

1. **[06. Object-Oriented Programming & Inheritance](06_oop_and_inheritance.md)**  
   *Why Next:* See how descriptors and `__init_subclass__` power class inheritance, MRO, and `@dataclass`.
2. **[Design Patterns: Creational Patterns](../design_patterns/02_creational_patterns.md)**  
   *Why Next:* Use metaclasses and factory decorators to build Singleton and Factory patterns.
3. **[Design Patterns: Structural Patterns](../design_patterns/03_structural_patterns.md)**  
   *Why Next:* Learn how descriptors and function decorators implement Python structural patterns.

