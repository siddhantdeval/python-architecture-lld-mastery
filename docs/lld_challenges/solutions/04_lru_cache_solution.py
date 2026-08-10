"""
Python LLD Solution: Challenge 4 - Multi-Tiered In-Memory LRU Cache with TTL
Author: Senior Engineering Candidate
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Iterator
import time
import threading
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("LRUCache")


# ============================================================================
# 1. Custom Doubly Linked List Node & Data Structure
# ============================================================================

class Node:
    """Doubly Linked List node holding cache key, value, and TTL metadata."""

    def __init__(self, key: Any, value: Any, ttl_seconds: Optional[float] = None):
        self.key: Any = key
        self.value: Any = value
        self.expiry_time: Optional[float] = (time.monotonic() + ttl_seconds) if ttl_seconds else None
        self.prev: Optional["Node"] = None
        self.next: Optional["Node"] = None

    def is_expired(self) -> bool:
        """Returns True if current monotonic time exceeds node expiry timestamp."""
        if self.expiry_time is None:
            return False
        return time.monotonic() >= self.expiry_time


class DoublyLinkedList:
    """O(1) Doubly Linked List managing LRU node order."""

    def __init__(self):
        # Sentinel dummy head and tail nodes
        self.head = Node(None, None)
        self.tail = Node(None, None)
        self.head.next = self.tail
        self.tail.prev = self.head

    def add_to_head(self, node: Node) -> None:
        """Inserts node immediately after dummy head (MRU position)."""
        node.prev = self.head
        node.next = self.head.next
        if self.head.next:
            self.head.next.prev = node
        self.head.next = node

    def remove_node(self, node: Node) -> None:
        """Unlinks an existing node from the list in O(1) time."""
        if node.prev and node.next:
            node.prev.next = node.next
            node.next.prev = node.prev
            node.prev = None
            node.next = None

    def move_to_head(self, node: Node) -> None:
        """Moves an existing node to head (refreshes MRU status)."""
        self.remove_node(node)
        self.add_to_head(node)

    def remove_tail(self) -> Optional[Node]:
        """Removes and returns node immediately before dummy tail (LRU position)."""
        if self.tail.prev == self.head:
            return None  # List is empty
        lru_node = self.tail.prev
        if lru_node:
            self.remove_node(lru_node)
            return lru_node
        return None


# ============================================================================
# 2. Strategy Pattern for Cache Eviction
# ============================================================================

class EvictionStrategy(ABC):
    """Abstract Strategy interface for cache eviction."""

    @abstractmethod
    def record_access(self, node: Node) -> None:
        pass

    @abstractmethod
    def evict(self, dll: DoublyLinkedList, hashmap: Dict[Any, Node]) -> Optional[Node]:
        pass


class LRUEvictionStrategy(EvictionStrategy):
    """Least Recently Used (LRU) eviction strategy."""

    def record_access(self, node: Node) -> None:
        # Handled dynamically by CacheEngine via dll.move_to_head()
        pass

    def evict(self, dll: DoublyLinkedList, hashmap: Dict[Any, Node]) -> Optional[Node]:
        lru_node = dll.remove_tail()
        if lru_node and lru_node.key in hashmap:
            del hashmap[lru_node.key]
            logger.info(f"LRUEviction: Evicted key='{lru_node.key}'")
            return lru_node
        return None


# ============================================================================
# 3. Thread-Safe Cache Engine & Container Protocols
# ============================================================================

class CacheEngine:
    """
    Production-grade, thread-safe In-Memory Cache with LRU Eviction, TTL Expiration,
    and native Python container protocols (__getitem__, __setitem__, __delitem__, __contains__, __len__).
    """

    def __init__(self, capacity: int, eviction_strategy: Optional[EvictionStrategy] = None):
        if capacity <= 0:
            raise ValueError("Cache capacity must be greater than zero.")

        self._capacity = capacity
        self._eviction_strategy = eviction_strategy or LRUEvictionStrategy()
        self._hashmap: Dict[Any, Node] = {}
        self._dll = DoublyLinkedList()
        self._lock = threading.RLock()

        # Telemetry metrics
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def hit_count(self) -> int:
        return self._hits

    @property
    def miss_count(self) -> int:
        return self._misses

    @property
    def eviction_count(self) -> int:
        return self._evictions

    @property
    def hit_ratio(self) -> float:
        total = self._hits + self._misses
        return (self._hits / total) if total > 0 else 0.0

    def put(self, key: Any, value: Any, ttl_seconds: Optional[float] = None) -> None:
        """Stores key-value pair with optional per-key TTL expiration."""
        with self._lock:
            if key in self._hashmap:
                existing_node = self._hashmap[key]
                existing_node.value = value
                existing_node.expiry_time = (time.monotonic() + ttl_seconds) if ttl_seconds else None
                self._dll.move_to_head(existing_node)
                return

            if len(self._hashmap) >= self._capacity:
                evicted_node = self._eviction_strategy.evict(self._dll, self._hashmap)
                if evicted_node:
                    self._evictions += 1

            new_node = Node(key, value, ttl_seconds)
            self._hashmap[key] = new_node
            self._dll.add_to_head(new_node)

    def get(self, key: Any, default: Any = None) -> Any:
        """Retrieves value by key, returning default if missing or expired."""
        with self._lock:
            if key not in self._hashmap:
                self._misses += 1
                return default

            node = self._hashmap[key]
            if node.is_expired():
                # Lazy eviction on expired access
                self._dll.remove_node(node)
                del self._hashmap[key]
                self._misses += 1
                return default

            self._dll.move_to_head(node)
            self._hits += 1
            return node.value

    def cleanup_expired(self) -> int:
        """Active cleanup pass removing all expired items. Returns count removed."""
        with self._lock:
            expired_keys = [k for k, node in self._hashmap.items() if node.is_expired()]
            for k in expired_keys:
                node = self._hashmap[k]
                self._dll.remove_node(node)
                del self._hashmap[k]
            return len(expired_keys)

    # ------------------------------------------------------------------------
    # Pythonic Container Dunder Methods
    # ------------------------------------------------------------------------

    def __getitem__(self, key: Any) -> Any:
        val = self.get(key, default=None)
        if val is None and key not in self:
            raise KeyError(f"Key '{key}' not found or expired in cache.")
        return val

    def __setitem__(self, key: Any, value: Any) -> None:
        self.put(key, value)

    def __delitem__(self, key: Any) -> None:
        with self._lock:
            if key in self._hashmap:
                node = self._hashmap[key]
                self._dll.remove_node(node)
                del self._hashmap[key]
            else:
                raise KeyError(f"Key '{key}' not found in cache.")

    def __contains__(self, key: Any) -> bool:
        with self._lock:
            if key not in self._hashmap:
                return False
            node = self._hashmap[key]
            if node.is_expired():
                self._dll.remove_node(node)
                del self._hashmap[key]
                return False
            return True

    def __len__(self) -> int:
        with self._lock:
            return len(self._hashmap)

    def __iter__(self) -> Iterator[Any]:
        with self._lock:
            return iter(list(self._hashmap.keys()))


# ============================================================================
# 4. Verification Test Suite Execution
# ============================================================================

def run_test_suite():
    print("🚀 Starting LRU Cache with TTL Verification Test Suite...\n")

    # Test 1: LRU Eviction Order
    print("🧪 Test 1: $O(1)$ LRU Capacity Eviction...")
    cache = CacheEngine(capacity=2)
    cache["k1"] = "val1"
    cache["k2"] = "val2"

    _ = cache["k1"]  # Access k1 -> makes k1 MRU, k2 becomes LRU
    cache["k3"] = "val3"  # Evicts LRU (k2)

    assert "k2" not in cache
    assert cache["k1"] == "val1"
    assert cache["k3"] == "val3"
    assert len(cache) == 2
    assert cache.eviction_count == 1
    print("  ✅ LRU eviction order & capacity limit verified.")

    # Test 2: Per-Key TTL Expiration
    print("\n🧪 Test 2: Per-Key TTL Expiration...")
    cache.put("session_token", "sec_abc123", ttl_seconds=0.1)
    assert cache.get("session_token") == "sec_abc123"

    time.sleep(0.15)  # Wait for TTL expiration
    assert cache.get("session_token") is None
    assert "session_token" not in cache
    print("  ✅ Per-key TTL expiration & lazy eviction verified.")

    # Test 3: Thread Safety
    print("\n🧪 Test 3: Concurrent Multi-Threaded Read/Write Access...")
    concurrent_cache = CacheEngine(capacity=500)

    def worker(worker_id: int):
        for i in range(10):
            key = f"key_{worker_id}_{i}"
            concurrent_cache[key] = f"val_{i}"
            _ = concurrent_cache.get(key)

    threads = [threading.Thread(target=worker, args=(w,)) for w in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(concurrent_cache) == 100
    assert concurrent_cache.hit_ratio > 0.0
    print("  ✅ Thread-safe atomic access under 10 concurrent threads verified.")

    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_test_suite()
