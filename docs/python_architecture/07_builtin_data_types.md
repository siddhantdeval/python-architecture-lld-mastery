# Python Built-in Data Types, Methods & Operations

## Overview
This document is a comprehensive reference for Python's built-in data types, their internal implementations, mutability characteristics, common methods, and performance considerations. Each type includes practical usage patterns and gotchas relevant to backend engineering with FastAPI, SQLAlchemy, and Pydantic.

---

## Type Classification Map

```
                        Python Built-in Types
                                │
            ┌───────────────────┼───────────────────┐
            │                   │                   │
        Scalars            Containers           Special
            │                   │                   │
     ┌──────┼──────┐    ┌──────┼──────┐      ┌─────┼─────┐
     │      │      │    │      │      │      │     │     │
    int   float   bool  list  dict   set   None  bytes  type
     │      │      │    │      │      │
    str   complex       tuple  frozenset
```

### Mutability at a Glance

| Mutable (Can change after creation) | Immutable (Cannot change after creation) |
| :--- | :--- |
| `list`, `dict`, `set`, `bytearray` | `int`, `float`, `bool`, `str`, `tuple`, `frozenset`, `bytes`, `None` |

> **Why it matters**: Immutable objects are **hashable** (can be used as `dict` keys and `set` elements). Mutable objects are **not hashable** by default.

---

## 1. Numeric Types: `int`, `float`, `bool`, `complex`

### `int` — Arbitrary Precision Integer
Unlike JavaScript's `Number` (64-bit IEEE 754 float), Python integers have **unlimited precision**. There is no `Number.MAX_SAFE_INTEGER` ceiling.

```python
>>> 2 ** 1000  # 302-digit integer — works natively
10715086071862673209484250490600018105614048117055336074437503883703510511249361224931983788156958581275946729175531468251871452856923140435984577574698574803934567774824230985421074605062371141877954182153046474983581941267398767559165543946077062914571196477686542167660429831652624386837205668069376
```

### `float` — 64-bit IEEE 754 Double Precision
```python
>>> 0.1 + 0.2 == 0.3
False                  # Classic floating-point imprecision
>>> 0.1 + 0.2
0.30000000000000004

# Fix: Use Decimal for financial calculations
from decimal import Decimal
>>> Decimal("0.1") + Decimal("0.2") == Decimal("0.3")
True
```

### `bool` — Subclass of `int`
`bool` is literally a subclass of `int` where `True == 1` and `False == 0`.

```python
>>> isinstance(True, int)
True
>>> True + True
2
>>> sum([True, False, True, True])
3  # Counts truthy values
```

### Truthiness Rules (Falsy Values)
Every Python object has a boolean value. The following are **Falsy** (evaluate to `False`):

| Falsy Value | Type |
| :--- | :--- |
| `None` | NoneType |
| `False` | bool |
| `0`, `0.0`, `0j` | Numeric zeros |
| `""` | Empty string |
| `[]`, `()`, `{}`, `set()` | Empty containers |
| Custom objects with `__bool__()` returning `False` or `__len__()` returning `0` | User-defined |

```python
# Pythonic truthiness checks
if users:          # ✅ Instead of: if len(users) > 0
    process(users)

name = user.name or "Anonymous"  # ✅ Short-circuit default
```

---

## 2. `str` — Immutable Unicode Text Sequence

Python 3 strings are **immutable sequences of Unicode code points** (UTF-8 by default). Every string operation returns a **new** string object.

### Essential Methods

```python
text = "  Hello, World!  "

# Cleaning & Transformation
text.strip()              # "Hello, World!"  (removes leading/trailing whitespace)
text.lstrip()             # "Hello, World!  "
text.rstrip()             # "  Hello, World!"
text.lower()              # "  hello, world!  "
text.upper()              # "  HELLO, WORLD!  "
text.title()              # "  Hello, World!  "
text.capitalize()         # "  hello, world!  "
text.replace("World", "Python")  # "  Hello, Python!  "

# Searching
text.find("World")        # 9  (index of first occurrence, -1 if not found)
text.index("World")       # 9  (same but raises ValueError if not found)
text.count("l")           # 3
text.startswith("  Hello") # True
text.endswith("!  ")      # True
"World" in text           # True (membership test)

# Splitting & Joining
"a,b,c".split(",")        # ['a', 'b', 'c']
"hello world".split()     # ['hello', 'world'] (splits on any whitespace)
",".join(["a", "b", "c"]) # "a,b,c"
"line1\nline2".splitlines() # ['line1', 'line2']

# Type Checking
"hello".isalpha()          # True
"12345".isdigit()          # True
"hello123".isalnum()       # True
"   ".isspace()            # True

# Padding & Alignment
"42".zfill(5)              # "00042"
"hi".center(10, "-")       # "----hi----"
"hi".ljust(10, ".")        # "hi........"
"hi".rjust(10, ".")        # "........hi"
```

### String Formatting (3 Approaches)

```python
name, age = "Alice", 30

# 1. f-strings (Recommended — fastest, most readable)
f"Name: {name}, Age: {age}"

# 2. str.format()
"Name: {}, Age: {}".format(name, age)

# 3. % formatting (Legacy — avoid in new code)
"Name: %s, Age: %d" % (name, age)

# f-string advanced expressions
f"{name!r}"              # "Name: 'Alice'" (calls repr())
f"{age:05d}"             # "00030" (zero-padded to 5 digits)
f"{3.14159:.2f}"         # "3.14" (2 decimal places)
f"{1_000_000:,}"         # "1,000,000" (thousands separator)
```

### Encoding & Bytes Conversion
```python
text = "Hello 🌍"
encoded = text.encode("utf-8")    # b'Hello \xf0\x9f\x8c\x8d' (bytes object)
decoded = encoded.decode("utf-8") # "Hello 🌍" (back to str)
```

---

## 3. `list` — Mutable Dynamic Array

Internally implemented as a **C array of pointers** (`PyObject*[]`), not a linked list. Provides O(1) random access by index.

### Essential Methods & Operations

```python
nums = [3, 1, 4, 1, 5, 9]

# Adding Elements
nums.append(2)             # [3, 1, 4, 1, 5, 9, 2]  — O(1) amortized
nums.insert(0, 99)         # [99, 3, 1, 4, 1, 5, 9, 2] — O(n) shifts elements
nums.extend([6, 7])        # Appends iterable — O(k) where k = len(iterable)
[1, 2] + [3, 4]           # [1, 2, 3, 4] — Creates NEW list (O(n+m))

# Removing Elements
nums.pop()                 # Removes & returns last element — O(1)
nums.pop(0)                # Removes & returns first element — O(n)
nums.remove(4)             # Removes FIRST occurrence of value 4 — O(n)
del nums[2]                # Removes by index — O(n)
nums.clear()               # Removes all elements — O(1)

# Searching
nums = [3, 1, 4, 1, 5]
nums.index(4)              # 2 (index of first occurrence)
nums.count(1)              # 2 (number of occurrences)
4 in nums                  # True — O(n) linear scan

# Sorting & Reversing
nums.sort()                # In-place sort — O(n log n) Timsort
nums.sort(reverse=True)    # Descending in-place sort
sorted(nums)               # Returns NEW sorted list (original unchanged)
nums.reverse()             # In-place reversal — O(n)
list(reversed(nums))       # Returns NEW reversed list

# Copying
shallow = nums.copy()      # Shallow copy (same as nums[:])
import copy
deep = copy.deepcopy(nums) # Deep copy (recursively copies nested objects)
```

### Slicing Syntax: `list[start:stop:step]`
```python
data = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
data[2:5]       # [2, 3, 4]        (start=2, stop=5, exclusive)
data[:3]        # [0, 1, 2]        (first 3 elements)
data[-3:]       # [7, 8, 9]        (last 3 elements)
data[::2]       # [0, 2, 4, 6, 8]  (every 2nd element)
data[::-1]      # [9, 8, ..., 0]   (reversed copy)
data[1:7:2]     # [1, 3, 5]        (start=1, stop=7, step=2)
```

### List Comprehensions
```python
# Basic
squares = [x**2 for x in range(10)]

# With filter
evens = [x for x in range(20) if x % 2 == 0]

# Nested (flattening)
matrix = [[1, 2], [3, 4], [5, 6]]
flat = [num for row in matrix for num in row]  # [1, 2, 3, 4, 5, 6]

# With transformation
users = [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]
names = [u["name"].upper() for u in users]  # ['ALICE', 'BOB']
```

---

## 4. `tuple` — Immutable Sequence

Tuples are **immutable lists**. Once created, elements cannot be added, removed, or changed. Because they are immutable, they are **hashable** and can serve as `dict` keys.

```python
point = (10, 20)
rgb = (255, 128, 0)
single = (42,)          # Trailing comma required for single-element tuple!
empty = ()

# Unpacking
x, y = point            # x=10, y=20
first, *rest = (1, 2, 3, 4)  # first=1, rest=[2, 3, 4]
a, _, c = (1, 2, 3)     # _ discards middle value

# Named Tuples (Structured tuples with field names)
from collections import namedtuple
Point = namedtuple("Point", ["x", "y"])
p = Point(10, 20)
p.x  # 10
p.y  # 20
```

### Tuple vs List: When to Use Each

| Use `tuple` | Use `list` |
| :--- | :--- |
| Fixed-size heterogeneous data (`(lat, lng)`) | Variable-size homogeneous collections |
| Dict keys or set elements (hashable) | When you need `.append()`, `.sort()`, etc. |
| Function return values (`return status, data`) | Building results incrementally |
| Immutability guarantees (thread-safe reads) | When elements must change |

---

## 5. `dict` — Hash Map (Key-Value Store)

Python dicts are implemented as **hash tables** using open addressing. Since Python 3.7, insertion order is **guaranteed preserved**.

### Essential Methods & Operations

```python
user = {"name": "Alice", "age": 30, "role": "admin"}

# Access
user["name"]                # "Alice" — O(1) average, raises KeyError if missing
user.get("email")           # None — returns None if missing (no error)
user.get("email", "n/a")    # "n/a" — returns default if missing

# Modification
user["email"] = "a@b.com"   # Add or update — O(1)
user.update({"age": 31, "active": True})  # Merge dict
user |= {"city": "NYC"}     # Merge operator (Python 3.9+)
merged = user | {"extra": 1}  # Creates NEW merged dict (Python 3.9+)

# Removal
user.pop("age")             # Removes key, returns value (30) — O(1)
user.pop("missing", None)   # Returns None instead of KeyError
del user["role"]            # Removes key — raises KeyError if missing
user.clear()                # Removes all entries

# Iteration
user = {"name": "Alice", "age": 30}
user.keys()                 # dict_keys(['name', 'age'])
user.values()               # dict_values(['Alice', 30])
user.items()                # dict_items([('name', 'Alice'), ('age', 30)])

for key, value in user.items():
    print(f"{key}: {value}")

# Membership
"name" in user              # True — O(1) hash lookup (checks KEYS, not values)

# Safe Access Patterns
user.setdefault("role", "member")  # Returns existing value or inserts default
```

### Dict Comprehensions
```python
# Invert a dict
original = {"a": 1, "b": 2, "c": 3}
inverted = {v: k for k, v in original.items()}  # {1: 'a', 2: 'b', 3: 'c'}

# Filter
adults = {name: age for name, age in users.items() if age >= 18}

# From two lists
keys = ["name", "age", "role"]
values = ["Alice", 30, "admin"]
combined = dict(zip(keys, values))  # {'name': 'Alice', 'age': 30, 'role': 'admin'}
```

### `defaultdict` & `Counter` (from `collections`)
```python
from collections import defaultdict, Counter

# defaultdict: auto-initializes missing keys
word_groups = defaultdict(list)
for word in ["apple", "banana", "avocado", "blueberry"]:
    word_groups[word[0]].append(word)
# {'a': ['apple', 'avocado'], 'b': ['banana', 'blueberry']}

# Counter: frequency counting
text = "abracadabra"
Counter(text)  # Counter({'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1})
Counter(text).most_common(2)  # [('a', 5), ('b', 2)]
```

---

## 6. `set` & `frozenset` — Unordered Unique Collections

Sets are implemented as **hash tables storing only keys** (no values). All elements must be hashable. Provides O(1) membership testing.

### Essential Methods & Operations

```python
a = {1, 2, 3, 4, 5}
b = {4, 5, 6, 7, 8}

# Set Operations (Mathematical)
a | b          # Union:        {1, 2, 3, 4, 5, 6, 7, 8}
a & b          # Intersection: {4, 5}
a - b          # Difference:   {1, 2, 3}
a ^ b          # Symmetric Difference: {1, 2, 3, 6, 7, 8}

# Subset / Superset Checks
{1, 2} <= {1, 2, 3}    # True — issubset
{1, 2, 3} >= {1, 2}    # True — issuperset

# Modification (mutable set only)
a.add(10)               # Add single element — O(1)
a.update([11, 12])      # Add multiple elements
a.remove(3)             # Remove element — raises KeyError if missing
a.discard(99)           # Remove element — NO error if missing
a.pop()                 # Remove & return arbitrary element

# Deduplication Pattern
names = ["Alice", "Bob", "Alice", "Charlie", "Bob"]
unique = list(set(names))  # ['Alice', 'Bob', 'Charlie'] (order not guaranteed)

# Order-preserving deduplication (Python 3.7+)
unique_ordered = list(dict.fromkeys(names))  # ['Alice', 'Bob', 'Charlie']
```

### `frozenset` — Immutable & Hashable Set
```python
fs = frozenset([1, 2, 3])
# fs.add(4)  # ❌ AttributeError — immutable
d = {fs: "value"}  # ✅ Can be used as dict key (hashable)
```

### Set Comprehensions
```python
text = "hello world"
unique_chars = {c for c in text if c.isalpha()}  # {'h', 'e', 'l', 'o', 'w', 'r', 'd'}
```

---

## 7. `bytes` & `bytearray` — Binary Data

### `bytes` — Immutable Binary Sequence
```python
data = b"Hello"             # bytes literal (ASCII only)
data = bytes([72, 101])     # From integer sequence
data = "Hello 🌍".encode("utf-8")  # From string encoding

data[0]                     # 72 (integer, not character!)
data.hex()                  # '48656c6c6f'
bytes.fromhex("48656c6c6f") # b'Hello'
```

### `bytearray` — Mutable Binary Sequence
```python
buf = bytearray(b"Hello")
buf[0] = 74                # Mutate: b'Jello'
buf.extend(b" World")      # Append bytes
```

---

## 8. `None` — The Singleton Null Value

`None` is Python's null equivalent. It is a **singleton** — there is only ever one `None` object in the interpreter.

```python
# Always use `is` / `is not` for None checks (identity, not equality)
x = None
if x is None:       # ✅ Correct — checks object identity
    print("null")

if x == None:       # ❌ Wrong — calls __eq__, can be overridden
    print("null")

# Common patterns
def find_user(user_id: str) -> User | None:
    result = db.query(user_id)
    return result or None     # Returns None if result is falsy
```

---

## 9. Iterators & Iterables Protocol

### The Protocol
An **Iterable** is any object implementing `__iter__()` (returns an iterator).
An **Iterator** is any object implementing `__next__()` (returns the next value, raises `StopIteration` when exhausted).

```
Iterable ──__iter__()──► Iterator ──__next__()──► value
                                   ──__next__()──► value
                                   ──__next__()──► StopIteration
```

```python
# Under the hood of a for loop:
nums = [10, 20, 30]
iterator = iter(nums)       # nums.__iter__()
next(iterator)              # 10 — iterator.__next__()
next(iterator)              # 20
next(iterator)              # 30
next(iterator)              # StopIteration exception

# Equivalent for-loop desugaring:
for n in nums:
    print(n)
# is actually:
_iter = iter(nums)
while True:
    try:
        n = next(_iter)
        print(n)
    except StopIteration:
        break
```

### `zip`, `enumerate`, `map`, `filter`
```python
names = ["Alice", "Bob", "Charlie"]
ages = [30, 25, 35]

# zip: Pairs elements from multiple iterables
list(zip(names, ages))           # [('Alice', 30), ('Bob', 25), ('Charlie', 35)]

# enumerate: Adds index counter to iterable
for i, name in enumerate(names, start=1):
    print(f"{i}. {name}")        # 1. Alice, 2. Bob, 3. Charlie

# map: Apply function to every element
list(map(str.upper, names))      # ['ALICE', 'BOB', 'CHARLIE']

# filter: Keep elements matching predicate
list(filter(lambda x: x > 28, ages))  # [30, 35]

# any / all: Boolean aggregation
any([False, False, True])        # True (at least one truthy)
all([True, True, True])          # True (all truthy)
all([True, False, True])         # False
```

---

## 10. Performance Complexity Cheat Sheet

| Operation | `list` | `dict` | `set` | `tuple` |
| :--- | :--- | :--- | :--- | :--- |
| **Index Access** `[i]` | O(1) | — | — | O(1) |
| **Key Lookup** `[k]` | — | O(1) avg | — | — |
| **Membership** `in` | O(n) | O(1) | O(1) | O(n) |
| **Append** | O(1)* | O(1) | O(1) | — |
| **Insert at front** | O(n) | — | — | — |
| **Delete by value** | O(n) | O(1) | O(1) | — |
| **Sort** | O(n log n) | — | — | — |
| **Iteration** | O(n) | O(n) | O(n) | O(n) |

*O(1) amortized — occasional O(n) when internal array resizes.

> **Practical Rule**: If you need fast membership checks (`x in collection`), use `set` or `dict` (O(1)), not `list` (O(n)). This is the #1 performance optimization in Python application code.

---

## 11. Type Conversion & Introspection

```python
# Type Conversion
int("42")          # 42
float("3.14")      # 3.14
str(42)            # "42"
list("abc")        # ['a', 'b', 'c']
tuple([1, 2, 3])   # (1, 2, 3)
set([1, 2, 2, 3])  # {1, 2, 3}
dict([("a", 1)])   # {'a': 1}
bool(0)            # False
bool("")           # False
bool([])           # False
bool(None)         # False
bool(1)            # True
bool("hi")         # True

# Type Introspection
type(42)                  # <class 'int'>
isinstance(42, int)       # True — preferred for type checking
isinstance(42, (int, float))  # True — check against multiple types
issubclass(bool, int)     # True — bool inherits from int
```

---

## 💡 Summary: Choosing the Right Data Structure

```
Need ordered, mutable collection?       ──► list
Need ordered, immutable collection?      ──► tuple
Need key-value mapping?                  ──► dict
Need unique elements + fast membership?  ──► set
Need hashable unique collection?         ──► frozenset
Need binary data?                        ──► bytes / bytearray
Need a null/sentinel value?              ──► None
Need precise decimal arithmetic?         ──► decimal.Decimal
Need date/time values?                   ──► datetime.datetime
```

---

## ⏭️ Next Recommended Topics / Learning Path

Based on built-in data types, container complexity, and mutability rules covered here, proceed to:

1. **[05. Advanced Python Concepts & Design Patterns](05_advanced_python_concepts.md)**  
   *Why Next:* Learn how data structures implement custom iteration protocols (`__iter__`, `__next__`), generators, and dunders.
2. **[06. Object-Oriented Programming & Inheritance](06_oop_and_inheritance.md)**  
   *Why Next:* Explore how custom classes use `__slots__` and `@dataclass` to optimize memory over standard `dict` containers.
3. **[LLD Challenge 4: Multi-Tiered LRU Cache with TTL](../lld_challenges/00_problem_statements.md#challenge-4-multi-tiered-in-memory-lru-cache-with-ttl)**  
   *Why Next:* Implement custom Doubly Linked List + Hash Map data structures in Python from scratch.

