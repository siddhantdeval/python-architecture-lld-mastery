# SOLID Principles in Python

> **Related Architectural References:**
> - For the 4 Pillars of OOP (Encapsulation, Abstraction, Inheritance, Polymorphism) & Composition vs Inheritance, see **[08. OOP Principles in Python](../python_architecture/08_oop_principles.md)**.
> - For CPython Class Mechanics, MRO, `__slots__`, and `@dataclass`, see **[06. OOP & Inheritance in Python](../python_architecture/06_oop_and_inheritance.md)**.
> - For practical LLD interview challenges applying SOLID, see **[Python OOP LLD Suite](../lld_challenges/00_problem_statements.md)**.

## Overview
The **SOLID** principles are 5 fundamental object-oriented design guidelines established by Robert C. Martin ("Uncle Bob"). While originally conceived for statically typed languages like C++ and Java, SOLID principles apply directly to modern Python software design.

Because Python features dynamic duck typing, first-class functions, and module-level namespaces, Python developers can achieve SOLID compliance with significantly less boilerplate than Java or C#.

---

## SOLID Principles Overview

```
 ┌───┐  Single Responsibility Principle
 │ S │  "A module/class should have one, and only one, reason to change."
 └───┘
 ┌───┐  Open/Closed Principle
 │ O │  "Software entities should be open for extension, closed for modification."
 └───┘
 ┌───┐  Liskov Substitution Principle
 │ L │  "Subtypes must be substitutable for their base types without breaking code."
 └───┘
 ┌───┐  Interface Segregation Principle
 │ I │  "Clients should not be forced to depend on interfaces they do not use."
 └───┘
 ┌───┐  Dependency Inversion Principle
 │ D │  "High-level modules should depend on abstractions, not concrete details."
 └───┘
```

---

## 1. Single Responsibility Principle (SRP)

> *"A class or module should have one, and only one, reason to change."*

SRP encourages building focused, single-purpose classes and modules instead of monolithic "God objects."

### ❌ Violation: The "God Class" Pattern
```python
# BAD: UserHandler handles HTTP parsing, database access, business rules, AND email sending!
class UserHandler:
    async def handle_user_registration(self, request_body: dict):
        # 1. Validation
        if "@" not in request_body.get("email", ""):
            raise ValueError("Invalid email")

        # 2. Database Insertion
        db = connect_db()
        user_id = db.execute("INSERT INTO users VALUES (...)")

        # 3. Email Notification
        smtp = SMTPClient()
        smtp.send_email(request_body["email"], "Welcome!")

        return {"status": "ok", "id": user_id}
```
*Why it fails*: Changes to database schemas, validation rules, or email providers all require editing `UserHandler`.

### ✅ Pythonic SRP Refactoring
Separate concerns into dedicated, single-responsibility layers:

```python
# 1. Data Contract (Validation & Serialization)
class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str

# 2. Domain Service (Business Logic & Orchestration)
class UserService:
    def __init__(self, user_repo: UserRepository, email_service: EmailService):
        self.user_repo = user_repo
        self.email_service = email_service

    async def register_user(self, payload: UserRegisterRequest) -> User:
        user = await self.user_repo.create(payload)
        await self.email_service.send_welcome(user.email)
        return user

# 3. HTTP Controller (Routing only)
@router.post("/register")
async def register(payload: UserRegisterRequest, service: UserService = Depends()):
    return await service.register_user(payload)
```

---

## 2. Open/Closed Principle (OCP)

> *"Software entities should be open for extension, but closed for modification."*

You should be able to add new functionality without modifying existing tested code.

### ❌ Violation: `if/elif/else` Type Checking
```python
# BAD: Every time a new payment provider is added, this function MUST be edited!
class PaymentProcessor:
    def process(self, provider: str, amount: float):
        if provider == "stripe":
            print(f"Charging ${amount} via Stripe API")
        elif provider == "paypal":
            print(f"Charging ${amount} via PayPal API")
        elif provider == "crypto":
            print(f"Charging ${amount} via Web3 Wallet")
        else:
            raise ValueError("Unknown provider")
```

### ✅ Pythonic OCP Refactoring (Polymorphism via Protocols)
Use `typing.Protocol` or strategy dictionaries to allow extending behavior by adding new classes without editing existing functions:

```python
from typing import Protocol

# Interface (Closed for modification)
class PaymentGateway(Protocol):
    def process_payment(self, amount: float) -> bool: ...

# Extensions (Open for extension)
class StripeGateway:
    def process_payment(self, amount: float) -> bool:
        print(f"Stripe charged ${amount}")
        return True

class PayPalGateway:
    def process_payment(self, amount: float) -> bool:
        print(f"PayPal charged ${amount}")
        return True

class CryptoGateway:
    def process_payment(self, amount: float) -> bool:
        print(f"Crypto charged ${amount}")
        return True

# Service relies on Protocol abstraction — zero code changes needed for new gateways!
class PaymentService:
    def execute_payment(self, gateway: PaymentGateway, amount: float) -> bool:
        return gateway.process_payment(amount)
```

---

## 3. Liskov Substitution Principle (LSP)

> *"Objects of a superclass should be replaceable with objects of a subclass without altering the correctness of the program."*

A subclass must fulfill all behavioral contracts promised by its parent class.

### ❌ Violation: Raising `NotImplementedError` or Weakening Contracts
```python
class FlyingBird:
    def fly(self) -> str:
        return "Flying high!"

class Duck(FlyingBird):
    def fly(self) -> str:
        return "Duck flying!"

class Ostrich(FlyingBird):
    def fly(self) -> str:
        # BAD: Breaks parent contract! Calling fly() on Ostrich crashes code expecting a FlyingBird.
        raise NotImplementedError("Ostriches cannot fly!")
```

### ✅ Pythonic LSP Refactoring
Redesign hierarchy so subclasses do not inherit methods they cannot honor:

```python
class Bird:
    def __init__(self, name: str):
        self.name = name

class FlightlessBird(Bird):
    def run((self) -> str:
        return f"{self.name} is running fast!"

class FlyingBird(Bird):
    def fly(self) -> str:
        return f"{self.name} is flying high!"

class Duck(FlyingBird): pass
class Ostrich(FlightlessBird): pass
```

---

## 4. Interface Segregation Principle (ISP)

> *"Clients should not be forced to depend upon interfaces they do not use."*

Prefer small, focused interfaces over monolithic "fat" interfaces.

### ❌ Violation: Monolithic Interface
```python
from abc import ABC, abstractmethod

# BAD: Fat interface forcing implementations to handle methods they don't support!
class MultiFunctionDevice(ABC):
    @abstractmethod
    def print_doc(self, doc: str): ...
    @abstractmethod
    def scan_doc(self) -> str: ...
    @abstractmethod
    def fax_doc(self, doc: str): ...

class SimplePrinter(MultiFunctionDevice):
    def print_doc(self, doc: str): print("Printing")
    def scan_doc(self) -> str: raise NotImplementedError("Cannot scan")
    def fax_doc(self, doc: str): raise NotImplementedError("Cannot fax")
```

### ✅ Pythonic ISP Refactoring (Small `Protocol` Classes)
Break monolithic interfaces into small, single-purpose protocols:

```python
from typing import Protocol

class Printer(Protocol):
    def print_doc(self, doc: str): ...

class Scanner(Protocol):
    def scan_doc(self) -> str: ...

class Fax(Protocol):
    def fax_doc(self, doc: str): ...

# SimplePrinter ONLY implements Printer!
class BasicPrinter(Printer):
    def print_doc(self, doc: str):
        print(f"Printing: {doc}")

# Advanced All-in-One implements Printer, Scanner, and Fax!
class AllInOnePrinter(Printer, Scanner, Fax):
    def print_doc(self, doc: str): print("Printing")
    def scan_doc(self) -> str: return "Scanned text"
    def fax_doc(self, doc: str): print("Faxing")
```

---

## 5. Dependency Inversion Principle (DIP)

> *"High-level modules should not depend on low-level modules. Both should depend on abstractions."*

High-level business logic must not directly instantiate or depend on low-level technical infrastructure (e.g. specific DB drivers, file storage, or external APIs).

### ❌ Violation: Direct Hardcoded Low-Level Dependency
```python
# BAD: Business logic directly instantiates concrete Postgres database!
class OrderService:
    def __init__(self):
        # Tightly coupled to Postgres! Cannot swap DB or unit test without live DB.
        self.db = PostgresDatabaseConnection("localhost:5432")

    def create_order(self, order_data):
        self.db.query("INSERT INTO orders ...")
```

### ✅ Pythonic DIP Refactoring
Depend on `Protocol` abstractions and pass dependencies via `__init__` constructor injection:

```python
from typing import Protocol

# Low-level Abstraction
class DatabaseClient(Protocol):
    async def execute(self, query: str, params: tuple) -> None: ...

# Concrete Implementation 1
class PostgresDatabase:
    async def execute(self, query: str, params: tuple) -> None:
        print("Executing on Postgres DB")

# Concrete Implementation 2 (For Unit Testing)
class MockDatabase:
    async def execute(self, query: str, params: tuple) -> None:
        print("Mock execution — no network call")

# High-level Module depends on DatabaseClient protocol abstraction
class OrderService:
    def __init__(self, db: DatabaseClient):
        self.db = db  # Injected dependency

    async def create_order(self, order_data):
        await self.db.execute("INSERT INTO orders ...", (order_data,))
```

---

## 💡 Summary Matrix: SOLID in Modern Python

| Principle | Primary Problem Solved | Pythonic Solution Tool |
| :--- | :--- | :--- |
| **S** (Single Responsibility) | Tight coupling of unrelated concerns. | Separate Pydantic schemas, Service classes, Repositories, and Routers. |
| **O** (Open/Closed) | Editing existing code to add features. | Polymorphism using `typing.Protocol` or Strategy dictionary maps. |
| **L** (Liskov Substitution) | Subclasses breaking parent expectations. | Respect method contracts; avoid `NotImplementedError` in child classes. |
| **I** (Interface Segregation) | Classes forced to implement unneeded methods. | Small, single-method `Protocol` interfaces instead of giant `ABC`s. |
| **D** (Dependency Inversion) | Business logic tied to low-level infrastructure. | Constructor Injection (`__init__`) and FastAPI `Depends()` providers. |

---

## ⏭️ Next Recommended Topics / Learning Path

Based on SOLID principles covered here, proceed to:

1. **[05. Dependency Injection (DI) & Inversion of Control (IoC)](05_dependency_injection.md)**  
   *Why Next:* Deep-dive into practical constructor injection and FastAPI `Depends()` for Dependency Inversion (DIP).
2. **[Python Architecture: 08. Object-Oriented Programming (OOP) Principles](../python_architecture/08_oop_principles.md)**  
   *Why Next:* Connect SOLID architectural guidelines back to the 4 Pillars of OOP and Composition vs Inheritance.
3. **[Python OOP LLD Challenges Suite](../lld_challenges/00_problem_statements.md)**  
   *Why Next:* Solve production-grade low-level design interview problems using SOLID principles.

