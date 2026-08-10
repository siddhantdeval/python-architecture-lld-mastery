# Python Execution Engine & Bytecode Compilation

## Overview
This document details the internal architecture of CPython (the reference Python interpreter), tracing the lifecycle of Python code from source text (`.py`) down to virtual machine opcode execution, memory management, and bytecode caching.

---

## 1. Under-the-Hood Execution Pipeline

When executing a Python script (`python main.py`), the CPython interpreter executes a 4-stage processing pipeline:

```
Source Code (.py) ──► [Lexer / Tokenizer] ──► Tokens ──► [Parser] ──► AST
                                                                       │
                                                                       ▼
CPU Execution ◄── [Python VM (ceval.c)] ◄── Bytecode (.pyc) ◄── [Compiler]
```

### Stage 1: Lexing & Tokenization
- **Responsibility**: The Lexer breaks raw source text into a stream of syntactic tokens.
- **Mechanism**: Strips whitespace and comments while matching patterns against Python syntax keywords (`def`, `class`, `import`, `if`, `return`).
- **Dependencies**: Internal CPython `Parser/tokenizer.c`.

### Stage 2: Parsing & Abstract Syntax Tree (AST)
- **Responsibility**: Converts token streams into a hierarchical structural representation (AST).
- **Mechanism**: Enforces grammar rules (PEP specifications). If syntax is invalid, raises `SyntaxError` at this stage before any code executes.
- **Dependencies**: Python `ast` module, `Parser/pegen.c` (PEG Parser introduced in Python 3.9).

### Stage 3: Bytecode Compilation
- **Responsibility**: Transforms the high-level AST into stack-oriented instructions called **Bytecode**.
- **Mechanism**: 
  - Emits instructions like `LOAD_FAST`, `LOAD_CONST`, `CALL_FUNCTION`, `STORE_FAST`, `BINARY_ADD`.
  - Generates code objects (`PyCodeObject`) containing bytecode bytes, constants table, and variable names table.
- **Dependencies**: `Python/compile.c`.

### Stage 4: Execution via Python Virtual Machine (PVM)
- **Responsibility**: Evaluated bytecode instructions sequentially.
- **Mechanism**: 
  - The PVM is a stack-based virtual machine written in C.
  - Core evaluation loop resides in `Python/ceval.c` inside a gigantic `switch-case` loop processing opcodes.
  - PVM manipulates evaluation stacks, frame objects (`PyFrameObject`), and local/global namespaces.

---

## 2. Memory Management & The GIL

### Reference Counting & Cyclic Garbage Collector
- **Primary Mechanism**: Every Python object (`PyObject`) maintains a reference count field (`ob_refcnt`).
  - Incremented on variable assignment or parameter passing.
  - Decremented when variables go out of scope or are deleted (`del`).
  - When `ob_refcnt == 0`, memory is freed immediately via `PyObject_Free()`.
- **Cyclic GC**: A generational garbage collector (`gc` module) handles circular references (e.g. Object A points to Object B, and Object B points to Object A) using reference tracking across 3 generations (Gen 0, Gen 1, Gen 2).

### Global Interpreter Lock (GIL)
- **Definition**: A mutual exclusion lock that prevents multiple native OS threads from executing CPython bytecodes in parallel.
- **Rationale**: Protects CPython's memory management (`ob_refcnt`) from race conditions.
- **Impact**: Single-process CPython is CPU-bound single-threaded, but highly effective for I/O-bound concurrency.

---

## 3. Bytecode Caching (`__pycache__` & `.pyc` Files)

### Why `.pyc` Files Exist
Compiling source text to AST and bytecode incurs parsing overhead. To optimize import speed, CPython caches compiled `PyCodeObject` instances to disk as binary `.pyc` files under `__pycache__/`.

### File Naming Convention
```
__pycache__/security.cpython-39.pyc
```
- `security`: Base module name.
- `cpython-39`: Interpreter implementation (`cpython`) and version tag (`3.9`). Ensures bytecode compiled by Python 3.9 is never accidentally loaded by Python 3.12.

### Cache Invalidation Strategy
When importing a module, Python checks whether the `.pyc` file is valid using one of two strategies:
1. **Timestamp-based (Default)**: Compares the modification timestamp and file size of `security.py` against header metadata embedded in `security.cpython-39.pyc`.
2. **Hash-based (PEP 552)**: Compares a BLAKE2b hash of the source file content against the `.pyc` header.

```
[Import Module] ──► Check __pycache__/*.pyc
                          │
            ┌─────────────┴─────────────┐
        [Valid]                     [Invalid / Missing]
            │                           │
  Skip compilation stage      Compile .py ──► Write new .pyc
            │                           │
            └─────────────┬─────────────┘
                          │
                          ▼
              Execute Bytecode in PVM
```

> **Note**: Deleting `__pycache__` is completely safe. Python will re-compile modules on the next import. `.pyc` files should always be added to `.gitignore`.

---

## ⏭️ Next Recommended Topics / Learning Path

Based on the CPython bytecode and interpreter fundamentals covered here, proceed to:

1. **[07. Built-in Data Types, Methods & Operations](07_builtin_data_types.md)**  
   *Why Next:* Learn how CPython represents data structures (scalars, lists, dicts) at the object memory level.
2. **[02. Typing Ecosystem & Postponed Annotations](02_typing_and_annotations.md)**  
   *Why Next:* Understand how CPython's AST stringifies type annotations via PEP 563.
3. **[03. Web Execution Models: WSGI, ASGI & asyncio](03_wsgi_asgi_and_asyncio.md)**  
   *Why Next:* Explore how the GIL affects concurrent event loops and threadpool offloading.

