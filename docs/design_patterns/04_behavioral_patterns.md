# Behavioral Design Patterns in Python

## Overview
Behavioral patterns focus on algorithms, assignment of responsibilities between objects, and communication protocols.

Because Python treats functions as **first-class objects**, many traditional GoF behavioral patterns (like Strategy or Command) can be simplified using plain functions or lambdas instead of heavy class hierarchies.

---

## 1. Strategy Pattern

### Intent
Defines a family of algorithms, encapsulates each one, and makes them interchangeable at runtime.

### Pythonic Implementation
In languages like C++ or Java, Strategy requires an abstract interface class and multiple concrete subclasses. In Python, **functions can be passed directly as strategy parameters**.

```python
from typing import Callable

# Strategy Type Alias: function accepting amount (float) and returning discounted amount (float)
DiscountStrategy = Callable[[float], float]

# Concrete Strategy Functions
def no_discount(amount: float) -> float:
    return amount

def vip_discount(amount: float) -> float:
    return amount * 0.80  # 20% off

def seasonal_discount(amount: float) -> float:
    return amount * 0.90  # 10% off

# Context Class
class Order:
    def __init__(self, amount: float, discount_strategy: DiscountStrategy = no_discount):
        self.amount = amount
        self.discount_strategy = discount_strategy

    def calculate_total(self) -> float:
        return self.discount_strategy(self.amount)

# Usage:
order1 = Order(100.0, discount_strategy=vip_discount)
print(order1.calculate_total()) # 80.0

# Dynamic strategy change at runtime:
order1.discount_strategy = seasonal_discount
print(order1.calculate_total()) # 90.0
```

---

## 2. Observer Pattern / Event Bus

### Intent
Defines a one-to-many dependency between objects so that when one object changes state, all its dependents are notified automatically.

### Pythonic Async Implementation (Event Bus for FastAPI)
```python
import asyncio
from typing import Callable, Coroutine, Any

# Async Event Handler Signature
EventHandler = Callable[[dict[str, Any]], Coroutine[Any, Any, None]]

class AsyncEventBus:
    def __init__(self):
        self._subscribers: dict[str, list[EventHandler]] = {}

    def subscribe(self, event_name: str, handler: EventHandler):
        if event_name not in self._subscribers:
            self._subscribers[event_name] = []
        self._subscribers[event_name].append(handler)

    async def publish(self, event_name: str, payload: dict[str, Any]):
        handlers = self._subscribers.get(event_name, [])
        # Concurrently dispatch event to all subscribed async handlers:
        await asyncio.gather(*(handler(payload) for handler in handlers))

# Usage:
bus = AsyncEventBus()

async def send_welcome_email(data: dict):
    print(f"Email sent to {data['email']}")

async def log_user_registration(data: dict):
    print(f"Audit log: User {data['user_id']} registered")

bus.subscribe("user_registered", send_welcome_email)
bus.subscribe("user_registered", log_user_registration)

# Publish event:
# await bus.publish("user_registered", {"user_id": "u123", "email": "a@b.com"})
```

---

## 3. Command Pattern

### Intent
Encapsulates a request as an object, thereby letting you parameterize clients with different requests, queue or log requests, and support undoable operations.

### Pythonic Implementation
```python
from typing import Protocol

class Command(Protocol):
    def execute(self) -> None: ...
    def undo(self) -> None: ...

# Receiver
class TextDocument:
    def __init__(self):
        self.text = ""

    def append(self, string: str):
        self.text += string

    def delete_last(self, length: int):
        self.text = self.text[:-length]

# Concrete Command
class WriteCommand:
    def __init__(self, doc: TextDocument, text_to_write: str):
        self.doc = doc
        self.text_to_write = text_to_write

    def execute(self) -> None:
        self.doc.append(self.text_to_write)

    def undo(self) -> None:
        self.doc.delete_last(len(self.text_to_write))

# Invoker (History Manager)
class CommandInvoker:
    def __init__(self):
        self._history: list[Command] = []

    def execute_command(self, cmd: Command):
        cmd.execute()
        self._history.append(cmd)

    def undo_last(self):
        if self._history:
            cmd = self._history.pop()
            cmd.undo()

# Usage:
doc = TextDocument()
invoker = CommandInvoker()

invoker.execute_command(WriteCommand(doc, "Hello "))
invoker.execute_command(WriteCommand(doc, "World!"))
print(doc.text) # "Hello World!"

invoker.undo_last()
print(doc.text) # "Hello "
```

---

## 4. State Pattern

### Intent
Allows an object to alter its behavior when its internal state changes. The object will appear to change its class.

### Pythonic Implementation (Task Workflow State Machine)
```python
from abc import ABC, abstractmethod

class TaskContext; pass  # Forward declaration

class TaskState(ABC):
    @abstractmethod
    def start_progress(self, task: "TaskContext") -> None: ...
    @abstractmethod
    def complete(self, task: "TaskContext") -> None: ...

# Concrete States
class TodoState(TaskState):
    def start_progress(self, task: "TaskContext") -> None:
        print("Task moved: TODO -> IN_PROGRESS")
        task.set_state(InProgressState())

    def complete(self, task: "TaskContext") -> None:
        print("Cannot complete task directly from TODO")

class InProgressState(TaskState):
    def start_progress(self, task: "TaskContext") -> None:
        print("Task is already IN_PROGRESS")

    def complete(self, task: "TaskContext") -> None:
        print("Task moved: IN_PROGRESS -> COMPLETED")
        task.set_state(CompletedState())

class CompletedState(TaskState):
    def start_progress(self, task: "TaskContext") -> None:
        print("Cannot start progress on completed task")
    def complete(self, task: "TaskContext") -> None:
        print("Task is already COMPLETED")

# Context
class TaskContext:
    def __init__(self, title: str):
        self.title = title
        self._state: TaskState = TodoState()

    def set_state(self, state: TaskState):
        self._state = state

    def start(self): self._state.start_progress(self)
    def finish(self): self._state.complete(self)

# Usage:
t = TaskContext("Build Phase 3 Auth")
t.finish() # Cannot complete task directly from TODO
t.start()  # Task moved: TODO -> IN_PROGRESS
t.finish() # Task moved: IN_PROGRESS -> COMPLETED
```

---

## 5. Chain of Responsibility Pattern

### Intent
Passes requests along a chain of handlers. Upon receiving a request, each handler decides either to process the request or to pass it to the next handler in the chain.

> **ASGI / FastAPI Middleware**: ASGI middleware operates as a Chain of Responsibility where each middleware handles/transforms the request or calls `await call_next(request)`.

### Pythonic Implementation
```python
from typing import Optional

class Request:
    def __init__(self, user_role: str, is_authenticated: bool, data: str):
        self.user_role = user_role
        self.is_authenticated = is_authenticated
        self.data = data

class Handler(ABC):
    def __init__(self):
        self._next_handler: Optional["Handler"] = None

    def set_next(self, handler: "Handler") -> "Handler":
        self._next_handler = handler
        return handler

    @abstractmethod
    def handle(self, request: Request) -> Optional[str]:
        if self._next_handler:
            return self._next_handler.handle(request)
        return None

# Concrete Handlers
class AuthCheckHandler(Handler):
    def handle(self, request: Request) -> Optional[str]:
        if not request.is_authenticated:
            return "401 Unauthorized"
        return super().handle(request)

class AdminRoleCheckHandler(Handler):
    def handle(self, request: Request) -> Optional[str]:
        if request.user_role != "admin":
            return "403 Forbidden"
        return super().handle(request)

class DataProcessingHandler(Handler):
    def handle(self, request: Request) -> Optional[str]:
        return f"200 OK: Processed '{request.data}'"

# Building Chain: Auth -> Role -> Data
chain = AuthCheckHandler()
chain.set_next(AdminRoleCheckHandler()).set_next(DataProcessingHandler())

# Testing
req1 = Request(user_role="member", is_authenticated=False, data="secret")
print(chain.handle(req1)) # 401 Unauthorized

req2 = Request(user_role="member", is_authenticated=True, data="secret")
print(chain.handle(req2)) # 403 Forbidden

req3 = Request(user_role="admin", is_authenticated=True, data="secret")
print(chain.handle(req3)) # 200 OK: Processed 'secret'
```

---

## ⏭️ Next Recommended Topics / Learning Path

Based on Behavioral design patterns covered here, proceed to:

1. **[05. Dependency Injection & Inversion of Control](05_dependency_injection.md)**  
   *Why Next:* Learn how to inject behavior strategies and command processors using dependency injection containers.
2. **[LLD Challenge 3: Pluggable Notification Engine](../lld_challenges/00_problem_statements.md#challenge-3-pluggable-multi-channel-event-notification-engine)**  
   *Why Next:* Practice building an event-driven Observer & Decorator notification engine.
3. **[LLD Challenge 5: Ride-Sharing Dispatch Engine](../lld_challenges/00_problem_statements.md#challenge-5-ride-sharing-dispatch--dynamic-fare-calculation-engine)**  
   *Why Next:* Practice building a state machine (`TripState`) and dynamic pricing strategy calculator.

