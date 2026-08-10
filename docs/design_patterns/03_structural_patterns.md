# Structural Design Patterns in Python

## Overview
Structural patterns explain how to assemble objects and classes into larger structures while keeping these structures flexible and efficient.

In Python, structural patterns leverage dynamic duck typing, descriptors, first-class functions, and protocol classes (`typing.Protocol`) to reduce boilerplate.

---

## 1. Adapter Pattern

### Intent
Allows objects with incompatible interfaces to collaborate by wrapping an existing class with a new interface compatible with the client.

### Pythonic Implementation
```python
from typing import Protocol

# Expected Client Interface
class PaymentProcessor(Protocol):
    def process_payment(self, amount_cents: int) -> bool: ...

# Legacy / 3rd Party Service with incompatible interface
class ThirdPartyStripeSDK:
    def make_charge(self, dollars: float, currency_code: str) -> dict:
        print(f"Stripe charged ${dollars} {currency_code}")
        return {"status": "succeeded", "charge_id": "ch_123"}

# Adapter Class
class StripeAdapter(PaymentProcessor):
    def __init__(self, stripe_sdk: ThirdPartyStripeSDK):
        self.stripe_sdk = stripe_sdk

    def process_payment(self, amount_cents: int) -> bool:
        dollars = amount_cents / 100.0
        response = self.stripe_sdk.make_charge(dollars, currency_code="USD")
        return response.get("status") == "succeeded"

# Client code only interacts with PaymentProcessor protocol:
def checkout(processor: PaymentProcessor, total_cents: int):
    success = processor.process_payment(total_cents)
    if success:
        print("Checkout complete!")

checkout(StripeAdapter(ThirdPartyStripeSDK()), 2500)
```

### When to Use vs. Avoid
- ✅ **Use when**: You want to use an existing class, but its interface does not match the rest of your code, or when integrating third-party SDKs.
- ❌ **Avoid when**: You can directly modify the source code of the incompatible class to match your interface.

---

## 2. Structural Decorator vs. Python Language Decorator

### Intent
Attaches new responsibilities to an object dynamically without modifying its underlying class.

> **Important Distinction**: 
> - **GoF Decorator**: Object-oriented wrapper composition (`DecoratorClass(component)`).
> - **Python Language Decorator**: `@decorator` syntax (higher-order function wrapping).

### GoF Structural Decorator Implementation
```python
from typing import Protocol

class TextWriter(Protocol):
    def write(self, data: str) -> str: ...

class SimpleTextWriter:
    def write(self, data: str) -> str:
        return data

# Decorator Base
class TextWriterDecorator:
    def __init__(self, writer: TextWriter):
        self._writer = writer

    def write(self, data: str) -> str:
        return self._writer.write(data)

# Concrete Decorators
class EncryptionDecorator(TextWriterDecorator):
    def write(self, data: str) -> str:
        encrypted = f"ENCRYPTED({data})"
        return super().write(encrypted)

class CompressionDecorator(TextWriterDecorator):
    def write(self, data: str) -> str:
        compressed = f"COMPRESSED({data})"
        return super().write(compressed)

# Composing decorators dynamically at runtime:
writer = CompressionDecorator(EncryptionDecorator(SimpleTextWriter()))
print(writer.write("Hello World"))  # COMPRESSED(ENCRYPTED(Hello World))
```

---

## 3. Facade Pattern

### Intent
Provides a simplified, high-level interface to a complex subsystem of classes, library, or framework.

### Pythonic Implementation
```python
# Subsystem 1: Order Validation
class InventoryService:
    def check_stock(self, item_id: str) -> bool: return True

# Subsystem 2: Billing
class PaymentService:
    def charge_card(self, user_id: str, amount: float) -> bool: return True

# Subsystem 3: Shipping
class LogisticsService:
    def schedule_delivery(self, item_id: str, address: str) -> str: return "TRK-998"

# Subsystem 4: Notifications
class EmailService:
    def send_confirmation(self, user_id: str, tracking_id: str): pass

# Facade
class ECommerceOrderFacade:
    def __init__(self):
        self.inventory = InventoryService()
        self.payment = PaymentService()
        self.logistics = LogisticsService()
        self.email = EmailService()

    def place_order(self, user_id: str, item_id: str, amount: float, address: str) -> dict:
        """Simplified single entrypoint for client callers."""
        if not self.inventory.check_stock(item_id):
            raise RuntimeError("Item out of stock")
        
        if not self.payment.charge_card(user_id, amount):
            raise RuntimeError("Payment failed")

        tracking_id = self.logistics.schedule_delivery(item_id, address)
        self.email.send_confirmation(user_id, tracking_id)
        return {"status": "success", "tracking_id": tracking_id}
```

---

## 4. Repository & Unit of Work Patterns

### Intent
- **Repository**: Mediates between the domain and data mapping layers, acting like an in-memory collection of domain objects.
- **Unit of Work**: Maintains a list of objects affected by a business transaction and coordinates the writing out of changes.

### Pythonic Implementation (SQLAlchemy + FastAPI)
```python
from typing import Protocol, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models.user import User

# Repository Interface
class UserRepositoryProtocol(Protocol):
    async def get_by_id(self, user_id: str) -> Optional[User]: ...
    async def add(self, user: User) -> None: ...

# Concrete Repository
class SQLAlchemyUserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: str) -> Optional[User]:
        result = await self.session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def add(self, user: User) -> None:
        self.session.add(user)

# Unit of Work (Manages DB Transaction boundary)
class UnitOfWork:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.users = SQLAlchemyUserRepository(session)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.session.rollback()
        else:
            await self.session.commit()
```

### When to Use vs. Avoid
- ✅ **Use when**: You want to decouple business logic from raw SQL/ORM code, making unit testing with mock repositories trivial.
- ❌ **Avoid when**: Building simple CRUD applications where SQLAlchemy ORM models can be queried directly in service functions without over-complicating layers.

---

## 5. Proxy Pattern

### Intent
Provides a surrogate or placeholder for another object to control access to it (e.g., lazy initialization, caching, logging, or security checking).

### Pythonic Implementation
```python
from typing import Protocol, Optional

class DataFetcher(Protocol):
    def fetch_data(self, key: str) -> str: ...

# Heavy Real Subject
class RemoteAPIFetcher:
    def fetch_data(self, key: str) -> str:
        print(f"Executing expensive remote HTTP call for key: {key}")
        return f"Data for {key}"

# Caching Proxy
class CachingDataProxy:
    def __init__(self, real_fetcher: RemoteAPIFetcher):
        self._real_fetcher = real_fetcher
        self._cache: dict[str, str] = {}

    def fetch_data(self, key: str) -> str:
        if key not in self._cache:
            self._cache[key] = self._real_fetcher.fetch_data(key)
        else:
            print(f"Returning cached data for key: {key}")
        return self._cache[key]

# Usage:
fetcher = CachingDataProxy(RemoteAPIFetcher())
fetcher.fetch_data("user_100") # Remote call executed
fetcher.fetch_data("user_100") # Cache hit!
```

---

## ⏭️ Next Recommended Topics / Learning Path

Based on Structural design patterns covered here, proceed to:

1. **[04. Behavioral Design Patterns](04_behavioral_patterns.md)**  
   *Why Next:* Learn how objects interact and communicate using Strategy, Observer, Command, State, and Chain of Responsibility patterns.
2. **[05. Dependency Injection & Inversion of Control](05_dependency_injection.md)**  
   *Why Next:* Combine Repository & Unit of Work patterns with FastAPI `Depends()` dependency injection.
3. **[LLD Challenge 2: Multi-Acquirer Payment Router](../lld_challenges/00_problem_statements.md#challenge-2-multi-acquirer-payment-gateway-router)**  
   *Why Next:* Apply Strategy & Adapter patterns to build a fault-tolerant multi-acquirer payment gateway.

