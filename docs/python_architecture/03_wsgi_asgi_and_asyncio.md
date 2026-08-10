# Web Execution Models: WSGI, ASGI & asyncio Event Loop

## Overview
This document covers the architectural differences between WSGI (Synchronous) and ASGI (Asynchronous) web gateways, along with a deep-dive into the **Single Thread + Event Loop + Coroutines** execution model powering Uvicorn, FastAPI, and `asyncio`.

---

## 1. Multitasking Paradigms: Preemptive vs Cooperative

| Feature | Preemptive Multitasking (Threads / WSGI) | Cooperative Multitasking (Coroutines / ASGI) |
| :--- | :--- | :--- |
| **Control Switcher** | **OS Kernel** (Interrupts threads unpredictably) | **Code itself** (Yields control explicitly at `await`) |
| **Memory Footprint** | **High** (~1MB to 8MB stack per native thread) | **Ultra Low** (~few kilobytes per coroutine frame) |
| **Concurrency Limit** | Thousands of threads (Limited by RAM & OS context switches) | Hundreds of thousands of concurrent tasks |
| **Thread Safety** | Requires explicit locks/mutexes due to race conditions | No locks required for single-threaded state mutations |

---

## 2. Gateway Interfaces: WSGI vs. ASGI

```
WSGI (Synchronous):
Nginx ──► Gunicorn Worker (Thread 1) ──► Blocked on DB (Worker Idle) ──► Response
Nginx ──► Gunicorn Worker (Thread 2) ──► Blocked on DB (Worker Idle) ──► Response

ASGI (Asynchronous):
Nginx ──► Uvicorn (Event Loop Thread) ──► Task A pauses on DB ('await')
                                        ├──► Switch to Task B (Run CPU)
                                        └──► DB ready ──► Resume Task A
```

### WSGI (Web Server Gateway Interface — PEP 3333)
- **Frameworks**: Flask, Classic Django, Gunicorn, uWSGI.
- **Callable Interface**: `application(environ, start_response)`.
- **Execution Model**: **1 Request = 1 Thread / Process**.
- **Limitation**: When a request queries PostgreSQL or Redis, the worker thread is **completely blocked**. Handling 1,000 concurrent requests requires 1,000 threads, leading to high memory overhead and GIL context-switching churn.

### ASGI (Asynchronous Server Gateway Interface)
- **Frameworks**: FastAPI, Starlette, Uvicorn, Hypercorn.
- **Callable Interface**: `async def application(scope, receive, send)`.
- **Execution Model**: **Single Thread + Event Loop + Non-blocking I/O**.
- **Advantage**: Native support for HTTP/1.1, HTTP/2, WebSockets, and Server-Sent Events (SSE). When a request awaits I/O, the single thread immediately processes other incoming requests.

---

## 3. The ASGI Execution Model: Single Thread + Event Loop + Coroutines

The ASGI concurrency model relies on 3 interconnected components running inside a single native OS thread:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        SINGLE OS THREAD                                │
│                                                                        │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │                      EVENT LOOP (uvloop / libuv)               │   │
│   │  - Ready Queue: [Task A, Task C]                               │   │
│   │  - OS Poller: epoll (Linux) / kqueue (macOS)                   │   │
│   └──────────────────────────────┬─────────────────────────────────┘   │
│                                  │ Run Task A                          │
│                                  ▼                                     │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │                    COROUTINE FRAME (Task A)                    │   │
│   │  async def get_user():                                         │   │
│   │      result = await db.execute()  <-- Yields to loop           │   │
│   └────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘
```

### Component Breakdown
1. **Coroutines**: Functions declared with `async def`. Returned coroutine objects act as state machines storing instruction pointers (`f_lasti`) and local variables (`f_locals`).
2. **Event Loop (`uvloop` / `libuv`)**: A C-level loop maintaining a **Ready Queue** of runnable tasks and an **OS I/O Multiplexer** (`epoll` on Linux, `kqueue` on macOS).
3. **Single OS Thread**: Executes Python bytecodes sequentially without thread context-switching overhead.

---

## 4. Step-by-Step Non-Blocking Request Lifecycle

Trace of a FastAPI request invoking `await db.execute()`:

```
[Request Arrives] ──► Task Created & Placed in Ready Queue
                              │
                              ▼
                   [Event Loop Executes Task]
                              │
                              ▼
                    Hits 'await db.execute()'
                              │
                              ▼
            1. Send non-blocking socket request
            2. Register socket FD with epoll/kqueue
            3. Task suspends & yields control to loop
                              │
                              ▼
                   [Loop Processes Other Tasks]
                              │
                              ▼
                 OS Poller: "Socket FD ready!"
                              │
                              ▼
            Task moved back to Ready Queue ──► Resumes after 'await'
```

1. **Scheduling**: Uvicorn receives an HTTP connection, wraps the endpoint coroutine in an `asyncio.Task`, and pushes it to the Event Loop's Ready Queue.
2. **Execution**: The Event Loop pops the Task and executes CPU bytecode until it reaches `await db.execute()`.
3. **Suspension & Registration**: 
   - `asyncpg` writes SQL query bytes to a non-blocking socket (`O_NONBLOCK`).
   - Registers the file descriptor (`fd=12`) with the OS I/O multiplexer (`epoll`/`kqueue`).
   - The Task suspends itself and yields control back to the Event Loop.
4. **Multiplexing**: The Event Loop executes CPU code for other tasks while querying `epoll_wait()`.
5. **Wakeup & Resumption**: When PostgreSQL returns bytes to `fd=12`, the OS kernel notifies the Event Loop, which pushes the suspended Task back to the Ready Queue to finish processing.

---

## 5. Critical Engineering Rule: Handling CPU-Bound Blocking Operations

Because all coroutines share **a single OS thread**, executing CPU-heavy synchronous code inside an `async def` function freezes the entire application:

```python
# ❌ INCORRECT: Freezes the single OS thread for 2 seconds!
# All other concurrent users are completely blocked!
@app.post("/auth/hash")
async def bad_hash(password: str):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(14))
```

### The Fix: Threadpool Offloading
To prevent CPU-bound tasks from blocking the Event Loop, offload them to background worker threads using `asyncio.to_thread()`:

```python
# ✅ CORRECT: Offloads bcrypt to a worker thread while keeping Event Loop responsive!
import asyncio

@app.post("/auth/hash")
async def good_hash(password: str):
    hashed = await asyncio.to_thread(bcrypt.hashpw, password.encode(), bcrypt.gensalt(14))
    return {"hash": hashed.decode()}
```

---

## ⏭️ Next Recommended Topics / Learning Path

Based on WSGI, ASGI, and asyncio execution models covered here, proceed to:

1. **[04. Node.js to Python Mental Model & Interview Guide](04_nodejs_to_python_mental_model.md)**  
   *Why Next:* Compare Node.js's libuv event loop with Python's asyncio single-threaded event loop model.
2. **[Design Patterns: Behavioral Patterns](../design_patterns/04_behavioral_patterns.md)**  
   *Why Next:* Implement async event-driven Observer pub/sub systems and middleware processing pipelines.
3. **[LLD Challenge 1: In-Memory API Rate Limiter](../lld_challenges/00_problem_statements.md#challenge-1-in-memory-api-rate-limiter-system)**  
   *Why Next:* Put time-based state mechanics and thread-safety locks into practice.

