# Candidate LLD Resolution: Challenge 4 - Multi-Tiered In-Memory LRU Cache with TTL

> **Executable Python File:** [`04_lru_cache_solution.py`](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/04_lru_cache_solution.py)

---

## 👨‍💻 Candidate Metadata
- **Candidate Name:** Senior Engineering Candidate (Sample Solution)
- **Challenge Number & Title:** Challenge 4: Multi-Tiered In-Memory LRU Cache with TTL
- **Target Timebox:** 45 Minutes
- **Submission Date:** 2026-08-11

---

## 1. Requirements Clarification & Scope Invariants

### 1.1 In-Scope Functional Requirements
1. **$O(1)$ LRU Capacity Eviction:** Custom Doubly-Linked List + Hash Map data structure managing capacity and evicting Least Recently Used (LRU) keys in $O(1)$ time.
2. **Per-Key Time-to-Live (TTL):** Support optional per-key expiration (`ttl_seconds`), lazily evicting expired keys on access.
3. **Pythonic Container Protocol:** Expose dictionary interface (`__getitem__`, `__setitem__`, `__delitem__`, `__contains__`, `__len__`, `__iter__`).
4. **Thread Safety:** Enforce atomic thread-safe access using `threading.RLock()`.
5. **Cache Telemetry Metrics:** Expose `@property` methods for `hit_count`, `miss_count`, `eviction_count`, and `hit_ratio`.

### 1.2 Out-of-Scope / Non-Goals
- Persistence to disk / Redis RDB snapshotting (focus is in-memory process cache).

---

## 2. System Architecture & Class Structure

### 2.1 Domain Class Hierarchy (ASCII Diagram)

```
+------------------------------------+
|               Node                 |
+------------------------------------+
| - key: Any                         |
| - value: Any                       |
| - expiry_time: Optional[float]     |
| - prev: Node                       |
| - next: Node                       |
+------------------------------------+

+------------------------------------+               +------------------------------------+
|        DoublyLinkedList            |               |        <<Abstract Base>>           |
+------------------------------------+               |        EvictionStrategy            |
| + add_to_head(node): None          |               +------------------------------------+
| + remove_node(node): None          |               | + evict(dll, hashmap): Node        |
| + move_to_head(node): None         |               +-----------------+------------------+
| + remove_tail(): Node              |                                 ^
+------------------------------------+                                 |
                                                     +-----------------+------------------+
                                                     |        LRUEvictionStrategy         |
                                                     +------------------------------------+

                                         ^
                                         | Uses Composition
+----------------------------------------+------------------------------------------------------+
|                                     CacheEngine                                              |
+-----------------------------------------------------------------------------------------------+
| - _hashmap: Dict[Any, Node]                                                                   |
| - _dll: DoublyLinkedList                                                                      |
| - _lock: RLock                                                                                |
+-----------------------------------------------------------------------------------------------+
| + put(key, value, ttl_seconds): None                                                          |
| + get(key, default): Any                                                                      |
| + cleanup_expired(): int                                                                      |
| + __getitem__, __setitem__, __delitem__, __contains__, __len__                                |
+-----------------------------------------------------------------------------------------------+
```

---

## 3. Complete Python Implementation

Refer to the full, executable standalone file: **[`04_lru_cache_solution.py`](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/04_lru_cache_solution.py)**

---

## 4. Verification & Self-Executing Test Suite

Run test suite via terminal:
```bash
python3 docs/lld_challenges/solutions/04_lru_cache_solution.py
```

---

## 5. Design Tradeoffs & Scalability Analysis

### 5.1 Complexity Analysis
- **Time Complexity:**
  - `get()` / `__getitem__()`: $O(1)$ hash map lookup + $O(1)$ node move to head.
  - `put()` / `__setitem__()`: $O(1)$ hash map insert + $O(1)$ node add to head + $O(1)$ LRU eviction if full.
- **Space Complexity:** $O(N)$ where $N$ is max capacity limit.

### 5.2 Tradeoffs & Engineering Decisions
1. **Custom Doubly Linked List vs `collections.OrderedDict`:**
   - *Decision:* Implemented explicit `Node` and `DoublyLinkedList` classes with dummy sentinel head/tail nodes.
   - *Tradeoff:* Demonstrates underlying data structure mechanics and allows storing per-node TTL expiration timestamps directly in `Node`.

---

## ⏭️ Next Recommended Topics / Learning Path

1. **[00. Problem Statements: Challenge 5 Ride-Sharing Dispatch Engine](../00_problem_statements.md#challenge-5-ride-sharing-dispatch--dynamic-fare-calculation-engine)**  
   *Why Next:* Advance to the final Challenge 5 in the LLD progression suite.
2. **[Python Architecture: 07. Built-in Data Types](../../python_architecture/07_builtin_data_types.md)**  
   *Why Next:* Review container performance complexities ($O(1)$ vs $O(n)$ lookups).
