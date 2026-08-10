# Creational Design Patterns in Python

## Overview
Creational patterns abstract the instantiation process. They make a system independent of how its objects are created, composed, and represented.

In Python, because functions are first-class objects and modules are singletons by default, creational patterns are often simpler than in statically typed languages like Java or C++.

---

## 1. Factory Method Pattern

### Intent
Defines an interface for creating an object, but lets subclasses or helper functions decide which class to instantiate.

### Pythonic Implementation
In Python, factories do not require complex class hierarchies; a factory function or class method (`@classmethod`) is often the most Pythonic approach.

```python
from typing import Protocol

class NotificationSender(Protocol):
    async def send(self, recipient: str, message: str) -> None:
        ...

class EmailNotification:
    async def send(self, recipient: str, message: str) -> None:
        print(f"Sending Email to {recipient}: {message}")

class SMSNotification:
    async def send(self, recipient: str, message: str) -> None:
        print(f"Sending SMS to {recipient}: {message}")

class PushNotification:
    async def send(self, recipient: str, message: str) -> None:
        print(f"Sending Push to {recipient}: {message}")

# Factory Function
def get_notification_sender(channel_type: str) -> NotificationSender:
    senders = {
        "email": EmailNotification,
        "sms": SMSNotification,
        "push": PushNotification,
    }
    sender_cls = senders.get(channel_type.lower())
    if not sender_cls:
        raise ValueError(f"Unsupported notification channel: {channel_type}")
    return sender_cls()
```

### When to Use vs. Avoid
- ✅ **Use when**: You don't know ahead of time the exact types of objects your code will work with, or you want to extend internal components easily.
- ❌ **Avoid when**: You only ever instantiate one concrete class. A plain `NotificationSender()` constructor call is cleaner.

---

## 2. Abstract Factory Pattern

### Intent
Provides an interface for creating families of related or dependent objects without specifying their concrete classes.

### Pythonic Implementation
```python
from abc import ABC, abstractmethod

# Abstract Products
class DatabaseConnection(ABC):
    @abstractmethod
    def connect(self) -> str: ...

class QueryCompiler(ABC):
    @abstractmethod
    def compile_select(self, table: str) -> str: ...

# Concrete Products (PostgreSQL)
class PostgresConnection(DatabaseConnection):
    def connect(self) -> str:
        return "Connected to PostgreSQL"

class PostgresQueryCompiler(QueryCompiler):
    def compile_select(self, table: str) -> str:
        return f"SELECT * FROM \"{table}\" LIMIT 100;"

# Concrete Products (SQLite)
class SQLiteConnection(DatabaseConnection):
    def connect(self) -> str:
        return "Connected to SQLite"

class SQLiteQueryCompiler(QueryCompiler):
    def compile_select(self, table: str) -> str:
        return f"SELECT * FROM `{table}` LIMIT 100;"

# Abstract Factory
class DatabaseProviderFactory(ABC):
    @abstractmethod
    def create_connection(self) -> DatabaseConnection: ...
    @abstractmethod
    def create_compiler(self) -> QueryCompiler: ...

# Concrete Factories
class PostgresFactory(DatabaseProviderFactory):
    def create_connection(self) -> DatabaseConnection:
        return PostgresConnection()
    def create_compiler(self) -> QueryCompiler:
        return PostgresQueryCompiler()

class SQLiteFactory(DatabaseProviderFactory):
    def create_connection(self) -> DatabaseConnection:
        return SQLiteConnection()
    def create_compiler(self) -> QueryCompiler:
        return SQLiteQueryCompiler()
```

### When to Use vs. Avoid
- ✅ **Use when**: A system must be independent of how its products are created and must work with multiple families of products (e.g. cross-platform UI toolkits, multi-database engines).
- ❌ **Avoid when**: You don't have multiple product families. It introduces high boilerplate.

---

## 3. Singleton Pattern

### Intent
Ensures a class has only one instance and provides a global point of access to it.

### Pythonic Implementation Options

#### Option A: Module-Level Singleton (Recommended Pythonic Approach)
In Python, **modules are cached in `sys.modules` on first import**. A file containing an initialized object is naturally a thread-safe singleton.

```python
# config.py
class Settings:
    def __init__(self):
        self.db_url = "postgresql://localhost:5432/db"
        self.secret_key = "supersecret"

# Initialized instance at module import
settings = Settings()

# Usage across app:
# from config import settings
```

#### Option B: Metaclass Singleton
If you require class instantiation syntax `Settings()` to return the same instance every time:

```python
class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            instance = super().__call__(*args, **kwargs)
            cls._instances[cls] = instance
        return cls._instances[cls]

class DatabasePool(metaclass=SingletonMeta):
    def __init__(self):
        self.connection_string = "pooled_connection"

# pool1 and pool2 are the EXACT same object instance:
pool1 = DatabasePool()
pool2 = DatabasePool()
assert pool1 is pool2  # True
```

### When to Use vs. Avoid
- ✅ **Use when**: Strictly one instance of a resource must coordinate actions across the system (e.g. thread pool, connection pool, app settings).
- ❌ **Avoid when**: Used merely as a hidden global variable. Singletons make unit testing difficult because state leaks between test runs.

---

## 4. Builder Pattern

### Intent
Separates the construction of a complex object from its representation, allowing the same construction process to create different representations.

### Pythonic Implementation
In Python, dataclasses or Pydantic models with keyword arguments often replace simple Builders. For complex objects with step-by-step validation, a fluent Builder interface is effective.

```python
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class HttpRequest:
    url: str
    method: str = "GET"
    headers: dict = field(default_factory=dict)
    params: dict = field(default_factory=dict)
    body: Optional[str] = None
    timeout: int = 30

class HttpRequestBuilder:
    def __init__(self, url: str):
        self._request = HttpRequest(url=url)

    def set_method(self, method: str) -> "HttpRequestBuilder":
        self._request.method = method.upper()
        return self

    def add_header(self, key: str, value: str) -> "HttpRequestBuilder":
        self._request.headers[key] = value
        return self

    def set_json_body(self, payload: str) -> "HttpRequestBuilder":
        self._request.body = payload
        self._request.headers["Content-Type"] = "application/json"
        return self

    def build(self) -> HttpRequest:
        if not self._request.url.startswith(("http://", "https://")):
            raise ValueError("Invalid URL protocol")
        return self._request

# Fluent Usage:
req = (
    HttpRequestBuilder("https://api.example.com/data")
    .set_method("POST")
    .set_json_body('{"key": "value"}')
    .add_header("Authorization", "Bearer token123")
    .build()
)
```

### When to Use vs. Avoid
- ✅ **Use when**: Object creation involves multi-step processes, complex parameter validation, or optional parameter combinations.
- ❌ **Avoid when**: Objects can be constructed cleanly in a single `__init__` or Pydantic model instantiation.

---

## 5. Prototype Pattern

### Intent
Creates new objects by cloning an existing instance rather than constructing from scratch.

### Pythonic Implementation
Python's standard library `copy` module (`copy.copy` and `copy.deepcopy`) implements the Prototype pattern natively.

```python
import copy

class ReportTemplate:
    def __init__(self, title: str, header: dict, sections: list):
        self.title = title
        self.header = header
        self.sections = sections

    def clone(self, deep: bool = True) -> "ReportTemplate":
        if deep:
            return copy.deepcopy(self)
        return copy.copy(self)

# Usage
base_template = ReportTemplate(
    title="Monthly Executive Report",
    header={"company": "Acme Corp", "confidential": True},
    sections=["Summary", "Financials", "Appendix"],
)

# Rapidly create specific instance by cloning base template:
q1_report = base_template.clone()
q1_report.title = "Q1 Financial Report"
```

### When to Use vs. Avoid
- ✅ **Use when**: Direct object creation is computationally expensive (e.g. requires network/disk operations) and copying an existing instance is faster.
- ❌ **Avoid when**: Object state is simple and cheap to construct via `__init__`.

---

## ⏭️ Next Recommended Topics / Learning Path

Based on Creational design patterns covered here, proceed to:

1. **[03. Structural Design Patterns](03_structural_patterns.md)**  
   *Why Next:* Learn how to compose objects into larger structures using Adapter, Decorator, Facade, Proxy, and Repository patterns.
2. **[05. Dependency Injection & Inversion of Control](05_dependency_injection.md)**  
   *Why Next:* Move beyond manual factory methods to framework-assisted Dependency Injection (`__init__` & FastAPI `Depends()`).
3. **[Python Architecture: 05. Advanced Python Concepts](../python_architecture/05_advanced_python_concepts.md)**  
   *Why Next:* Deep-dive into metaclasses (`__init_subclass__`) used in Singleton and Factory registrations.

