# Concurrency, Multithreading & asyncio in CPython

> **Related Documents:**
> - [03. Web Execution Models: WSGI, ASGI & asyncio](03_wsgi_asgi_and_asyncio.md)
> - [01. Execution Engine & Bytecode Compilation](01_execution_engine_and_bytecode.md)

---

## Overview

Concurrency in CPython is defined by the interaction between native OS threads, process memory isolation, non-blocking I/O multiplexing, and the **Global Interpreter Lock (GIL)**. Understanding when to use multithreading, multiprocessing, or asynchronous coroutines is critical for architecting high-performance backend microservices.

---

## 1. Concurrency vs. Parallelism in Python

- **Concurrency:** Handling multiple tasks at once by interleaving execution during I/O waits or CPU context switches.
- **Parallelism:** Executing multiple CPU instructions simultaneously on separate hardware CPU cores.

```
Concurrency (Single Core - Interleaved):
Task A: █──wait──█──wait──█
Task B: ──█──wait──█──wait─

Parallelism (Multi-Core - Simultaneous):
Core 1 (Task A): ████████████
Core 2 (Task B): ████████████
```

---

## 2. CPython GIL & Execution Models

| Execution Model | Mechanism | GIL Impact | Ideal Workload | Overhead |
| :--- | :--- | :--- | :--- | :--- |
| **`threading`** | OS Threads (`pthread`) | Blocked by GIL for CPU bytecode | Network / Disk I/O bound | Low memory, shared process memory |
| **`multiprocessing`** | Separate OS Processes | Bypass GIL (Each process has its own PVM) | CPU-bound computation (Image/Math processing) | High memory, IPC serialization cost |
| **`asyncio`** | Single Thread + Event Loop | Operates within 1 thread under GIL | High-concurrency network I/O (Web APIs) | Ultra-low memory, cooperative multitasking |

---

## 3. Lock Primitives & Concurrency Hazards

When multiple OS threads access shared mutable state, race conditions occur unless protected by locks:

```python
import threading
import time

class ConcurrentCounter:
    def __init__(self):
        self._count = 0
        self._lock = threading.RLock()

    def increment(self):
        with self._lock:
            current = self._count
            time.sleep(0.0001)  # Context switch trigger
            self._count = current + 1

    @property
    def count(self) -> int:
        with self._lock:
            return self._count
```

---

## 4. `concurrent.futures` Executors

Use `ThreadPoolExecutor` for blocking network calls and `ProcessPoolExecutor` for CPU-heavy tasks:

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import hashlib

def hash_data(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()

# Offload CPU work to separate processes
with ProcessPoolExecutor() as executor:
    results = list(executor.map(hash_data, ["user1", "user2", "user3"]))
```

---

## ⏭️ Next Recommended Topics / Learning Path

1. **[03. Web Execution Models: WSGI, ASGI & asyncio](03_wsgi_asgi_and_asyncio.md)**  
   *Why Next:* Learn how Uvicorn and FastAPI apply event loops and threadpools to HTTP request lifecycles.
2. **[LLD Challenge 1: In-Memory API Rate Limiter](../lld_challenges/00_problem_statements.md#challenge-1-in-memory-api-rate-limiter-system)**  
   *Why Next:* Apply thread locks (`RLock`) to thread-safe rate limiting data structures.
