# Candidate LLD Resolution: Challenge 1 - In-Memory API Rate Limiter System

> **Reference Solution:** Exemplary Senior Candidate Resolution following the standardized LLD submission template.

---

## 👨‍💻 Candidate Metadata
- **Candidate Name:** Senior Engineering Candidate (Sample Solution)
- **Challenge Number & Title:** Challenge 1: In-Memory API Rate Limiter System
- **Target Timebox:** 45 Minutes
- **Submission Date:** 2026-08-10

---

## 1. Requirements Clarification & Scope Invariants

### 1.1 In-Scope Functional Requirements
1. **Multi-Tenant Rate Limiting:** Rate limit incoming requests by client identifier (`client_id` / `user_id` / `api_key`).
2. **Pluggable Algorithmic Strategies:** Implement abstract strategy interface (`RateLimiterStrategy`) supporting:
   - **Token Bucket Algorithm:** Smooth token refill per second based on elapsed time math.
   - **Sliding Window Counter Algorithm:** Accurate timestamp window counting using sliding deque logs.
3. **Structured Response Metadata:** Every rate check returns immutable `RateLimitResult` (`is_allowed`, `remaining_tokens`, `reset_after_seconds`).
4. **Thread Safety:** Ensure atomic bucket updates under high-concurrency multi-threaded access without race conditions.
5. **Pythonic Middleware Ergonomics:** Expose a callable manager (`__call__`) to act as a lightweight middleware / decorator interface.

### 1.2 Out-of-Scope / Non-Goals
- Persistence layer / distributed coordination (e.g., Redis cluster / database persistence).
- AsyncIO event loop integration (focus is clean synchronous OOP core; async wrappers can decorate this core).

### 1.3 Key Assumptions & Edge Cases
- **Time Replenishment Math:** Token refill is calculated lazily during `allow_request()` based on `time.monotonic()` delta, avoiding background daemon threads.
- **Clock Drift Safety:** Uses `time.monotonic()` instead of `time.time()` to protect against system wall-clock synchronization jumps.
- **Fine-Grained Locking:** Thread safety managed via `threading.RLock()` per strategy instance / bucket map.

---

## 2. System Architecture & Class Structure

### 2.1 Domain Class Hierarchy (ASCII Diagram)

```
                    +-----------------------------------------+
                    |           <<Abstract Base>>             |
                    |          RateLimiterStrategy            |
                    +-----------------------------------------+
                    | + allow_request(client_id): Result      |
                    | + get_metrics(client_id): Dict          |
                    +--------------------+--------------------+
                                         ^
                                         |
            +----------------------------+----------------------------+
            |                                                         |
+-----------+-------------------------+                   +-----------+-------------------------+
|     TokenBucketRateLimiter          |                   |     SlidingWindowRateLimiter          |
+-------------------------------------+                   +-------------------------------------+
| - capacity: int                     |                   | - max_requests: int                 |
| - refill_rate_per_sec: float        |                   | - window_seconds: float             |
| - _buckets: Dict[str, TokenBucket]  |                   | - _logs: Dict[str, deque]           |
| - _lock: RLock                      |                   | - _lock: RLock                      |
+-------------------------------------+                   +-------------------------------------+

                                         ^
                                         | Uses Composition
+----------------------------------------+------------------------------------------------------+
|                                   RateLimiterManager                                         |
+-----------------------------------------------------------------------------------------------+
| - _strategy: RateLimiterStrategy                                                              |
+-----------------------------------------------------------------------------------------------+
| + is_allowed(client_id: str): RateLimitResult                                                 |
| + __call__(client_id: str): RateLimitResult                                                   |
+-----------------------------------------------------------------------------------------------+
```

### 2.2 Core Responsibilities & Design Patterns Used

| Entity / Class Name | Responsibilities | Python OOP / Design Pattern |
| :--- | :--- | :--- |
| `RateLimitResult` | Immutable value object carrying rate check outcome metadata | Data Classes (`@dataclass(frozen=True)`) |
| `RateLimiterStrategy` | Defines abstract contract for all rate limiting algorithms | Abstract Base Class (`abc.ABC`, `@abstractmethod`) |
| `TokenBucketRateLimiter` | Token bucket algorithm with lazy fractional token refill math | Strategy Pattern, Encapsulation (`_buckets`, `RLock`) |
| `SlidingWindowRateLimiter`| Sliding window timestamp counter using double-ended queue | Strategy Pattern, Composition (`collections.deque`) |
| `RateLimiterManager` | Client-facing facade and middleware wrapper | Facade Pattern, Pythonic Magic Method (`__call__`) |

---

## 3. Complete Python Implementation

```python
"""
Python LLD Solution: In-Memory API Rate Limiter Framework
Author: Senior Engineering Candidate
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from collections import deque
from typing import Dict, Optional
import time
import threading


# ============================================================================
# 1. Immutable Value Objects & Domain Exceptions
# ============================================================================

@dataclass(frozen=True)
class RateLimitResult:
    """
    Immutable response object containing rate limit evaluation metadata.
    """
    is_allowed: bool
    remaining_tokens: int
    reset_after_seconds: float

    def __repr__(self) -> str:
        status = "ALLOWED" if self.is_allowed else "THROTTLED"
        return (
            f"<RateLimitResult status={status} remaining={self.remaining_tokens} "
            f"reset_in={self.reset_after_seconds:.2f}s>"
        )


class RateLimiterException(Exception):
    """Base exception for Rate Limiter domain errors."""
    pass


# ============================================================================
# 2. Abstract Strategy Contract
# ============================================================================

class RateLimiterStrategy(ABC):
    """
    Abstract Base Class defining the contract for rate limiting algorithms.
    """

    @abstractmethod
    def allow_request(self, client_id: str) -> RateLimitResult:
        """
        Evaluates whether a request from the specified client_id is allowed.
        Must be thread-safe and return a RateLimitResult.
        """
        pass

    @abstractmethod
    def reset(self, client_id: str) -> None:
        """Resets rate limiting state for a specific client."""
        pass


# ============================================================================
# 3. Concrete Strategy 1: Token Bucket Algorithm
# ============================================================================

class _SingleTokenBucket:
    """Internal encapsulated bucket state for a single client."""
    
    def __init__(self, capacity: int, refill_rate_per_sec: float):
        self.capacity: int = capacity
        self.refill_rate: float = refill_rate_per_sec
        self.tokens: float = float(capacity)
        self.last_refill_time: float = time.monotonic()

    def refill(self) -> None:
        now = time.monotonic()
        elapsed = now - self.last_refill_time
        if elapsed > 0:
            tokens_to_add = elapsed * self.refill_rate
            self.tokens = min(float(self.capacity), self.tokens + tokens_to_add)
            self.last_refill_time = now


class TokenBucketRateLimiter(RateLimiterStrategy):
    """
    Token Bucket Rate Limiter implementation.
    Tokens refill continuously over time up to a maximum capacity.
    """

    def __init__(self, capacity: int, refill_rate_per_sec: float):
        if capacity <= 0 or refill_rate_per_sec <= 0:
            raise ValueError("Capacity and refill rate must be positive values.")

        self._capacity = capacity
        self._refill_rate = refill_rate_per_sec
        self._buckets: Dict[str, _SingleTokenBucket] = {}
        self._lock = threading.RLock()

    def allow_request(self, client_id: str) -> RateLimitResult:
        with self._lock:
            if client_id not in self._buckets:
                self._buckets[client_id] = _SingleTokenBucket(
                    self._capacity, self._refill_rate
                )

            bucket = self._buckets[client_id]
            bucket.refill()

            if bucket.tokens >= 1.0:
                bucket.tokens -= 1.0
                remaining = int(bucket.tokens)
                return RateLimitResult(
                    is_allowed=True,
                    remaining_tokens=remaining,
                    reset_after_seconds=0.0
                )
            else:
                tokens_needed = 1.0 - bucket.tokens
                reset_after = tokens_needed / self._refill_rate
                return RateLimitResult(
                    is_allowed=False,
                    remaining_tokens=0,
                    reset_after_seconds=reset_after
                )

    def reset(self, client_id: str) -> None:
        with self._lock:
            self._buckets.pop(client_id, None)


# ============================================================================
# 4. Concrete Strategy 2: Sliding Window Counter Algorithm
# ============================================================================

class SlidingWindowRateLimiter(RateLimiterStrategy):
    """
    Sliding Window Counter Rate Limiter.
    Tracks precise timestamps of requests within a moving window.
    """

    def __init__(self, max_requests: int, window_seconds: float):
        if max_requests <= 0 or window_seconds <= 0:
            raise ValueError("Max requests and window seconds must be positive.")

        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._logs: Dict[str, deque] = {}
        self._lock = threading.RLock()

    def allow_request(self, client_id: str) -> RateLimitResult:
        now = time.monotonic()
        cutoff = now - self._window_seconds

        with self._lock:
            if client_id not in self._logs:
                self._logs[client_id] = deque()

            log = self._logs[client_id]

            # Evict timestamps outside current sliding window
            while log and log[0] <= cutoff:
                log.popleft()

            if len(log) < self._max_requests:
                log.append(now)
                remaining = self._max_requests - len(log)
                return RateLimitResult(
                    is_allowed=True,
                    remaining_tokens=remaining,
                    reset_after_seconds=0.0
                )
            else:
                oldest_timestamp = log[0]
                reset_after = max(0.0, oldest_timestamp + self._window_seconds - now)
                return RateLimitResult(
                    is_allowed=False,
                    remaining_tokens=0,
                    reset_after_seconds=reset_after
                )

    def reset(self, client_id: str) -> None:
        with self._lock:
            self._logs.pop(client_id, None)


# ============================================================================
# 5. Facade & Manager Component
# ============================================================================

class RateLimiterManager:
    """
    Gateway Facade managing client requests using a configured strategy.
    Supports callable execution syntax (`manager(client_id)`).
    """

    def __init__(self, strategy: RateLimiterStrategy):
        self._strategy = strategy

    @property
    def strategy(self) -> RateLimiterStrategy:
        """Exposes current active rate limiter strategy."""
        return self._strategy

    def is_allowed(self, client_id: str) -> RateLimitResult:
        """Delegates rate limiting check to underlying strategy."""
        return self._strategy.allow_request(client_id)

    def __call__(self, client_id: str) -> RateLimitResult:
        """Magic method enabling instance callable middleware usage."""
        return self.is_allowed(client_id)

    def __repr__(self) -> str:
        return f"<RateLimiterManager strategy={self._strategy.__class__.__name__}>"

```

---

## 4. Verification & Self-Executing Test Suite

```python
# ============================================================================
# 6. Automated Unit & Integration Test Suite
# ============================================================================

def run_test_suite():
    print("🚀 Starting Rate Limiter LLD Verification Test Suite...\n")

    # ------------------------------------------------------------------------
    # Test 1: Token Bucket Basic Capacity & Consumption
    # ------------------------------------------------------------------------
    print("🧪 Test 1: Token Bucket Capacity & Consumption...")
    tb_strategy = TokenBucketRateLimiter(capacity=3, refill_rate_per_sec=1.0)
    limiter = RateLimiterManager(tb_strategy)

    res1 = limiter("user_free_tier")
    assert res1.is_allowed == True and res1.remaining_tokens == 2
    
    res2 = limiter("user_free_tier")
    assert res2.is_allowed == True and res2.remaining_tokens == 1
    
    res3 = limiter("user_free_tier")
    assert res3.is_allowed == True and res3.remaining_tokens == 0

    # 4th request must be throttled
    res4 = limiter("user_free_tier")
    assert res4.is_allowed == False and res4.remaining_tokens == 0
    assert res4.reset_after_seconds > 0.0
    print("  ✅ Token Bucket burst capacity & throttling verified.")

    # ------------------------------------------------------------------------
    # Test 2: Token Bucket Lazy Refill Verification
    # ------------------------------------------------------------------------
    print("🧪 Test 2: Token Bucket Lazy Refill Math...")
    time.sleep(1.1)  # Sleep 1.1s to allow 1 token refill
    res_after_refill = limiter("user_free_tier")
    assert res_after_refill.is_allowed == True
    print("  ✅ Lazy token replenishment timing verified.")

    # ------------------------------------------------------------------------
    # Test 3: Sliding Window Counter Eviction
    # ------------------------------------------------------------------------
    print("🧪 Test 3: Sliding Window Counter Mechanics...")
    sw_strategy = SlidingWindowRateLimiter(max_requests=2, window_seconds=1.0)
    sw_limiter = RateLimiterManager(sw_strategy)

    assert sw_limiter("client_abc").is_allowed == True
    assert sw_limiter("client_abc").is_allowed == True
    assert sw_limiter("client_abc").is_allowed == False  # Throttled

    time.sleep(1.05)  # Wait for window sliding eviction
    assert sw_limiter("client_abc").is_allowed == True  # Window slid, request allowed
    print("  ✅ Sliding Window timestamp eviction verified.")

    # ------------------------------------------------------------------------
    # Test 4: Multi-Thread Concurrency Safety
    # ------------------------------------------------------------------------
    print("🧪 Test 4: High-Concurrency Thread Safety...")
    concurrent_limiter = RateLimiterManager(
        TokenBucketRateLimiter(capacity=100, refill_rate_per_sec=10.0)
    )
    allowed_count = 0
    lock = threading.Lock()

    def worker():
        nonlocal allowed_count
        for _ in range(10):
            res = concurrent_limiter("concurrent_user")
            if res.is_allowed:
                with lock:
                    allowed_count += 1

    threads = [threading.Thread(target=worker) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # 10 threads x 10 requests = 100 requests total. Capacity is 100 -> exactly 100 allowed.
    assert allowed_count == 100, f"Expected 100 allowed requests, got {allowed_count}"
    print("  ✅ Thread-safe atomic execution under 10 concurrent threads verified.")

    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_test_suite()
```

---

## 5. Design Tradeoffs & Scalability Analysis

### 5.1 Complexity Analysis
- **Time Complexity:**
  - `TokenBucketRateLimiter.allow_request()`: $O(1)$ constant time for lazy refill arithmetic and bucket dictionary lookup.
  - `SlidingWindowRateLimiter.allow_request()`: $O(K)$ amortized time where $K$ is the number of expired timestamps evicted from the client deque.
- **Space Complexity:**
  - $O(N)$ where $N$ is the number of unique active client IDs in memory.

### 5.2 Tradeoffs & Engineering Decisions
1. **Lazy Refill vs Background Sweeper Thread:**
   - *Decision:* Implemented time delta math (`time.monotonic()`) during `allow_request()` calls instead of running background daemon threads per bucket.
   - *Tradeoff:* Saves CPU idle cycles and avoids complex background thread lifecycle management. Memory for inactive clients remains in dictionary until explicit `reset()` or cache eviction is added.
2. **Reentrant Lock (`RLock`) vs Lock-Free Datastructures:**
   - *Decision:* Used `threading.RLock()` around bucket dictionary updates.
   - *Tradeoff:* Provides guaranteed thread safety across multi-threaded Python runtimes (CPython GIL compatible). For ultra-high concurrency distributed environments, moving state to Redis via atomic Lua scripts is the natural next scaling step.

---

## ⏭️ Next Recommended Topics / Learning Path

Based on the In-Memory Rate Limiter sample solution completed here, proceed to:

1. **[00. Problem Statements: Challenge 2 Multi-Acquirer Payment Router](../00_problem_statements.md#challenge-2-multi-acquirer-payment-gateway-router)**  
   *Why Next:* Move to Challenge 2 in the LLD progression suite to practice Strategy & Fallback Chain patterns.
2. **[Design Patterns: Strategy Pattern](../../design_patterns/04_behavioral_patterns.md#1-strategy-pattern)**  
   *Why Next:* Review Python first-class function strategy patterns.
3. **[Design Patterns: Decorator Pattern](../../design_patterns/03_structural_patterns.md#2-decorator-pattern)**  
   *Why Next:* Learn how to wrap rate limiters as function decorators.

