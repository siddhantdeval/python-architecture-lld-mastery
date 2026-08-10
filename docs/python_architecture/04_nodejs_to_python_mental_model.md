# Node.js to Python Technical Mental Model & Interview Guide

## Overview
This document provides a high-level technical bridge for engineers coming from a **Node.js (JavaScript/TypeScript)** background transitioning to **Python / FastAPI**. It highlights critical differences in event loop behavior, concurrency, memory, scope, context management, and object model internals frequently asked in senior technical interviews.

---

## 1. Concurrency & Event Loop: Node.js vs. Python `asyncio`

| Concept | Node.js (V8 + libuv) | Python (`asyncio` + `uvloop`) |
| :--- | :--- | :--- |
| **Execution Trigger** | **Eager**: Creating a `new Promise(...)` starts executing code **immediately**. | **Lazy**: Invoking `async def foo()` returns a coroutine object. It **does NOT run** until `await` or `asyncio.create_task()` is called. |
| **Thread Locking** | No GIL. Single V8 isolate per process. | **GIL (Global Interpreter Lock)**: Native OS threads cannot execute Python bytecode simultaneously. |
| **CPU Parallelism** | Worker Threads (`worker_threads`) or `cluster` module. | `multiprocessing` module or `ProcessPoolExecutor` (bypasses GIL by spawning distinct OS processes). |
| **Microtasks vs Tasks** | `Promise.then` (Microtasks) vs `setTimeout` (Macrotasks). | `asyncio.Task` queue & handle callbacks. |

```js
// 🟡 Node.js (Eager): Prints "Started" IMMEDIATELY upon line 2 execution!
const promise = new Promise((resolve) => {
    console.log("Started");
    resolve(42);
});
```

```python
# 🟢 Python (Lazy): Calling async def does NOTHING until awaited or scheduled!
async def get_data():
    print("Started")
    return 42

coro = get_data()  # Nothing printed! Returns <coroutine object>
result = await coro  # NOW "Started" is printed!
```

---

## 2. Resource & Memory Lifecycle: `with` / `async with` (Context Managers)

In Node.js, resource cleanup (closing DB connections, file streams) is handled via `try...finally` blocks or modern `using` syntax.

Python uses **Context Managers** (`with` and `async with`) backed by protocol magic methods:

### Synchronous Context Manager Protocol
```python
class DBConnection:
    def __enter__(self):
        self.conn = connect_db()
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.conn.close()  # Guaranteed cleanup even if exceptions occur!

with DBConnection() as conn:
    conn.query()
```

### Asynchronous Context Manager Protocol (`async with`)
Used extensively in FastAPI DB sessions (`AsyncSession`), Redis clients, and HTTP connection pools:
```python
class AsyncRedisSession:
    async def __aenter__(self):
        self.client = await redis.connect()
        return self.client

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

async with AsyncRedisSession() as redis:
    await redis.get("key")
```

---

## 3. Data Structures & Mutability Traps

### Immutable vs Mutable Core Primitives
- **Tuples `()`**: Immutable lists. Hashable (can be used as `dict` keys).
- **Lists `[]`**: Mutable arrays.
- **Dicts `{}`**: Key-value maps (guaranteed insertion-ordered since Python 3.7).
- **Sets `{}`**: Hash tables storing unique elements.

### ⚠️ Top Interview Trap: Mutable Default Arguments
Unlike JavaScript default parameter evaluation on every call, Python default argument expressions are evaluated **ONCE when the module is imported**.

```python
# ❌ BUG: The same list instance is shared across ALL function calls!
def add_item(item: str, items: list = []):
    items.append(item)
    return items

print(add_item("a"))  # ['a']
print(add_item("b"))  # ['a', 'b']  <-- Unexpected shared state!

# ✅ CORRECT: Use None as sentinel default value
def add_item_safe(item: str, items: list | None = None):
    if items is None:
        items = []
    items.append(item)
    return items
```

---

## 4. Scope Resolution: LEGB Rule vs JavaScript Lexical Scope

JavaScript has block scoping (`let`, `const`) and function scoping (`var`). 

Python resolves variable names using the **LEGB Rule** (Local $\rightarrow$ Enclosing $\rightarrow$ Global $\rightarrow$ Built-in):

```
┌─────────────────────────────────────────┐
│ Local (Inside current function/lambda)  │
└────────────────────┬────────────────────┘
                     ▼
┌─────────────────────────────────────────┐
│ Enclosing (Nested outer functions)      │
└────────────────────┬────────────────────┘
                     ▼
┌─────────────────────────────────────────┐
│ Global (Module level scope)             │
└────────────────────┬────────────────────┘
                     ▼
┌─────────────────────────────────────────┐
│ Built-in (Python reserved namespace)    │
└─────────────────────────────────────────┘
```

To modify an outer variable inside a function, Python requires explicit scope keywords:
- `global x`: Rebinds variable at module top-level.
- `nonlocal x`: Rebinds variable in outer enclosing function closure.

---

## 5. Environment & Package Isolation: `node_modules` vs `.venv`

- **Node.js**: Dependencies are installed locally into a `./node_modules` directory relative to `package.json`. Multiple projects on the same machine can have different package versions naturally.
- **Python**: By default, `pip` installs packages **globally** into system Python site-packages!
- **Virtual Environments (`.venv`)**: Python isolates project dependencies by creating a standalone `.venv/` directory containing a dedicated `python` interpreter binary and `site-packages/` folder. Tools like `uv` or `poetry` automate this lifecycle.

---

## 💡 Quick Reference Checklist for Senior Python Interviews

1. **Q: Why is Python `asyncio` not truly multi-threaded?**
   > *A: CPython's GIL restricts execution to one native thread at a time for bytecode evaluation. `asyncio` achieves concurrency through non-blocking OS I/O multiplexing (`epoll`/`kqueue`), yielding control at `await`.*

2. **Q: What is the difference between `asyncio.gather()` and `Promise.all()`?**
   > *A: `Promise.all()` accepts promises that are already executing eagerly. `asyncio.gather()` takes coroutines/tasks and schedules them on the event loop concurrently.*

3. **Q: How do Python context managers ensure cleanup during exceptions?**
   > *A: `__exit__` (or `__aexit__`) receives exception details (`exc_type`, `exc_val`, `exc_tb`) and executes cleanup logic before the exception propagates.*

---

## ⏭️ Next Recommended Topics / Learning Path

Based on the Node.js to Python mental mapping covered here, proceed to:

1. **[05. Advanced Python Concepts & Design Patterns](05_advanced_python_concepts.md)**  
   *Why Next:* Deep-dive into function decorators, generators, descriptors, and metaclasses.
2. **[Design Patterns: Dependency Injection & IoC](../design_patterns/05_dependency_injection.md)**  
   *Why Next:* Compare Node.js dependency patterns with Python's constructor injection and FastAPI `Depends()`.
3. **[06. Object-Oriented Programming & Inheritance](06_oop_and_inheritance.md)**  
   *Why Next:* Understand Python class object mechanics vs JavaScript prototype chains.

