# Python Typing Ecosystem & PEP 563 Postponed Annotations

## Overview
This document explains Python's modern typing architecture, the 4-layer typing ecosystem, and the internal mechanics of PEP 563 (`from __future__ import annotations`).

---

## 1. The 4-Layer Python Typing Ecosystem

Python's typing architecture is **hybrid**: type hints are stored as metadata in the standard library, checked statically at build-time, and parsed at runtime by frameworks.

```
┌─────────────────────────────────────────────────────────┐
│  Layer 1: Core Syntax & Standard Library               │
│  PEP 484, PEP 563, PEP 604, typing, __annotations__     │
└────────────────────────────┬────────────────────────────┘
                             │ Read by
              ┌──────────────┴──────────────┐
              ▼                             ▼
┌───────────────────────────┐ ┌───────────────────────────┐
│ Layer 2: Static Checkers  │ │ Layer 3: Runtime Validation│
│ Mypy, Pyright, Typeshed   │ │ Pydantic v2, FastAPI      │
└───────────────────────────┘ └─────────────┬─────────────┘
                                            │ Bridges to
                                            ▼
                              ┌───────────────────────────┐
                              │ Layer 4: ORM & Data Layer │
                              │ SQLAlchemy 2.0 (Mapped[T])│
                              └───────────────────────────┘
```

### Layer Details & Responsibilities

| Layer | Components | Primary Role |
| :--- | :--- | :--- |
| **1. Standard Library** | `typing`, `__annotations__`, PEP 484/563/604 | Provides type primitives (`Union`, `Generic`, `Protocol`) and stores type metadata. Python's runtime interpreter **never enforces** these types natively. |
| **2. Static Analysis** | Mypy, Pyright (Pylance), `typeshed` | Analyzes `.py` files and `.pyi` stubs at design/CI time. Catches type bugs without executing code; drives IDE autocompletion. |
| **3. Runtime Validation** | Pydantic v2 (`pydantic-core`), FastAPI | Inspects type hints via `typing.get_type_hints()` to parse, validate, and serialize incoming HTTP request payloads or environment configs. |
| **4. ORM & Data Mapping** | SQLAlchemy 2.0 (`Mapped[T]`, `mapped_column()`) | Bridges static Python type hints directly to database column DDL specs (e.g. `Mapped[datetime]` $\rightarrow$ `TIMESTAMP`). |

---

## 2. Under the Hood: PEP 563 (`from __future__ import annotations`)

### The Problem it Solves
1. **Forward References & Circular Imports**: Referencing a class before it is defined (e.g., `def add_user(user: User)` when `User` is declared later) raises `NameError` at module import time unless quoted as `"User"`.
2. **Python 3.9 Syntax Backporting**: Modern union syntax `x: str | None` (PEP 604) causes a `TypeError: unsupported operand type(s) for |` at runtime in Python 3.9.

### Execution Mechanics (Phase 1 vs Phase 2)

#### Phase 1: AST Transformation (Module Import Time)
When Python imports a file containing `from __future__ import annotations`, the CPython compiler transforms all type annotations into **raw string literals** during AST compilation.

```python
# What you write in code:
def create_access_token(user_id: str | uuid.UUID) -> str: ...

# What Python internally compiles into AST:
def create_access_token(user_id: "str | uuid.UUID") -> "str": ...
```

- **No Execution**: The expression `str | uuid.UUID` is **never executed** during import.
- **Storage**: The raw string `"str | uuid.UUID"` is stored directly in `create_access_token.__annotations__`.
- **Zero Overhead**: Import is fast, and no `NameError` or `TypeError` is raised.

#### Phase 2: Deferred Evaluation (Framework Startup Time)
During normal function calls (`create_access_token("123")`), Python completely ignores type annotations. 

Evaluation happens **on-demand** when a framework (Pydantic, FastAPI, or SQLAlchemy) calls `typing.get_type_hints()`:

```
__annotations__ = {'user_id': "str | uuid.UUID"}
                      │
                      ▼
   typing.get_type_hints(func, globals())
                      │
                      ▼
   eval("str | uuid.UUID", globals(), locals())
                      │
                      ▼
   Returns Real Type Object: Union[str, uuid.UUID]
```

Because `eval()` runs at framework initialization (after the module has finished importing), all global variables, imports, and classes are fully loaded in `globals()`, allowing the string to evaluate safely.

---

## 3. Practical Guidelines for TaskFlow API

- **Python 3.9 Compatibility**: Always include `from __future__ import annotations` at the top of files using `X | Y` union syntax or ORM models.
- **ORM Model References**: In SQLAlchemy models (`app/db/models/`), using postponed annotations allows writing `Mapped[Organization]` instead of quoted `Mapped["Organization"]`.

---

## ⏭️ Next Recommended Topics / Learning Path

Based on the typing system and annotations mechanics covered here, proceed to:

1. **[06. Object-Oriented Programming & Inheritance](06_oop_and_inheritance.md)**  
   *Why Next:* Apply static typing annotations to class hierarchies, abstract methods (`abc.ABC`), and protocol classes (`typing.Protocol`).
2. **[08. Object-Oriented Programming (OOP) Principles](08_oop_principles.md)**  
   *Why Next:* Learn how `typing.Protocol` enables structural subtyping for Interface Segregation and Dependency Inversion.
3. **[05. Advanced Python Concepts](05_advanced_python_concepts.md)**  
   *Why Next:* Explore descriptor type annotations (`Mapped[T]`) and parameterized decorators.

