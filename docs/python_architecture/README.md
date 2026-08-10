# Python Architecture & Execution Reference Guide

This directory contains in-depth, technical documentation covering Python internals, memory management, typing systems, async web server execution models, Node.js mental mapping, advanced Python language concepts, and object-oriented programming patterns.

---

## 📚 Document Index

1. [01. Execution Engine & Bytecode Compilation](01_execution_engine_and_bytecode.md)
   - CPython execution pipeline (Lexing, AST, Compilation, PVM/`ceval.c`).
   - Memory management (Reference Counting & Generational Cyclic GC).
   - Global Interpreter Lock (GIL) mechanics.
   - Bytecode caching (`__pycache__` & `.pyc` invalidation rules).

2. [02. Typing Ecosystem & Postponed Annotations](02_typing_and_annotations.md)
   - The 4-Layer Typing Ecosystem (Standard Library, Static Checkers, Runtime Validation, ORM Mapping).
   - PEP 563 (`from __future__ import annotations`) postponed evaluation mechanics.
   - Phase 1 (AST Stringification) vs. Phase 2 (Deferred `eval()` via `typing.get_type_hints()`).
   - Python 3.9 compatibility for `X | Y` union operators.

3. [03. Web Execution Models: WSGI, ASGI & asyncio](03_wsgi_asgi_and_asyncio.md)
   - Preemptive (Threads/WSGI) vs. Cooperative (Coroutines/ASGI) multitasking.
   - Gateway standards: WSGI (PEP 3333) vs. ASGI.
   - Single Thread + Event Loop + Coroutines execution model (`uvloop`, `epoll`/`kqueue`).
   - Step-by-step non-blocking request lifecycle.
   - CPU-bound blocking pitfalls & `asyncio.to_thread` threadpool delegation.

4. [04. Node.js to Python Mental Model & Interview Guide](04_nodejs_to_python_mental_model.md)
   - Eager Promise execution (Node.js) vs Lazy Coroutine evaluation (Python).
   - `with` / `async with` Context Managers vs `try...finally`.
   - Mutable Default Argument trap (`def fn(x=[])`).
   - LEGB Scope Resolution (`global` & `nonlocal`).
   - `node_modules` vs `.venv` package isolation.

5. [05. Advanced Python Concepts & Design Patterns](05_advanced_python_concepts.md)
   - Python Data Model & Dunder Methods (`__call__`, `__getitem__`, `__repr__`).
   - Function & Parameterized Decorators (`@functools.wraps`).
   - Generators, Memory Streams & `yield from` sub-generator delegation.
   - Descriptor Protocol (`__get__`, `__set__`, `@property`, ORM `Mapped[T]`).
   - Metaclasses & Dynamic Class Construction (`__init_subclass__`).

6. [06. Object-Oriented Programming & Inheritance](06_oop_and_inheritance.md)
   - Everything is an Object (`type`, `id`, `isinstance`).
   - Class anatomy: Instance vs Class attributes, `@classmethod`, `@staticmethod`, `@property`.
   - Access conventions: Public, Protected (`_`), Name Mangling (`__`).
   - Inheritance patterns: Single, Multi-Level, Multiple (Mixins).
   - MRO & C3 Linearization (Diamond Problem resolution).
   - Abstract Base Classes (`abc.ABC`) vs Protocol Classes (`typing.Protocol`).
   - Composition over Inheritance pattern.
   - `__slots__` memory optimization & `@dataclass` boilerplate elimination.

7. [07. Built-in Data Types, Methods & Operations](07_builtin_data_types.md)
   - Type classification (Scalars, Containers, Special) & Mutability rules.
   - Numeric types (`int`, `float`, `bool`) & Truthiness/Falsy rules.
   - `str` methods, f-string formatting & encoding.
   - `list` operations, slicing syntax & comprehensions.
   - `tuple` unpacking, named tuples & immutability guarantees.
   - `dict` methods, merge operators, `defaultdict` & `Counter`.
   - `set` / `frozenset` mathematical operations & deduplication patterns.
   - `bytes` / `bytearray`, `None` identity checks, Iterator protocol.
   - Performance complexity cheat sheet (O(1) vs O(n) lookups).

8. [08. Object-Oriented Programming (OOP) Principles](08_oop_principles.md)
   - The Four Pillars of OOP (Encapsulation, Abstraction, Inheritance, Polymorphism) in Python.
   - Property getters/setters (`@property`) vs getter/setter methods.
   - Abstraction mechanics: Nominal (`abc.ABC`) vs Structural (`typing.Protocol`).
   - Polymorphism: Subtype, Duck Typing & Ad-hoc (`@singledispatch`).
   - SOLID Principles in Python with real-world architectural examples.
   - Composition vs Inheritance ("Favor Composition over Inheritance").

9. [09. Concurrency, Multithreading & asyncio](09_concurrency_multithreading_and_asyncio.md)
   - CPython GIL mechanics & memory isolation.
   - `threading` vs `multiprocessing` vs `asyncio` trade-off matrix.
   - Lock primitives (`RLock`, `Semaphore`) & race condition prevention.
   - `ThreadPoolExecutor` and `ProcessPoolExecutor` task offloading.

---

## 🔗 Concept Dependency Map

```
                  ┌─────────────────────────────────────┐
                  │ 01. CPython Interpreter Engine      │
                  │ Lexer ──► AST ──► Bytecode ──► PVM  │
                  └──────────────────┬──────────────────┘
                                     │
         ┌───────────────────────────┼───────────────────────────┐
         ▼                           ▼                           ▼
┌─────────────────┐        ┌───────────────────┐        ┌───────────────────┐
│ 07. Data Types  │        │ 03. Async (ASGI)  │        │ 06. OOP &         │
│ int/str/dict/.. │        │ Event Loop / I/O  │        │ Inheritance       │
└────────┬────────┘        └───────────────────┘        └────────┬──────────┘
         │                                                       │
         ▼                                          ┌────────────┴────────────┐
┌─────────────────┐                                 ▼                         ▼
│ 02. Typing      │                        ┌────────────────┐       ┌────────────────┐
│ PEP 563 (Eval)  │                        │ 05. Advanced   │       │ 08. OOP        │
└─────────────────┘                        │ Dunders/Decos  │       │ Principles &   │
                                           └────────────────┘       │ SOLID          │
                                                                    └────────────────┘
```


