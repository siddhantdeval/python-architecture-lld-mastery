# Python OOP Low-Level Design (LLD) Challenge Suite
> **Role:** Senior Staff Software Engineer / Tech Lead Interviewer  
> **Target:** Assessing Practical Object-Oriented Design & Pythonic Engineering Principles

---

## Suite Overview & Progression

| Challenge # | Topic / Domain | Level | Primary Python OOP Concepts Tested | Target Design Patterns | Reference Files |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Challenge 1** | In-Memory API Rate Limiter | Level 1 (Easy) | Abstract Base Classes (`abc`), Encapsulation, Dunder Methods (`__call__`), State Management | Strategy Pattern, Factory Pattern | [Sample Solution](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/01_rate_limiter_solution.md) |
| **Challenge 2** | Multi-Acquirer Payment Router | Level 2 (Easy-Medium) | Polymorphism, Inheritance vs Composition, Exception Handling, Dataclasses | Strategy Pattern, Chain of Responsibility | [Sample Solution](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/02_payment_router_solution.md) |
| **Challenge 3** | Pluggable Notification Engine | Level 3 (Medium) | Decoupling, Event-driven OOP, Extensibility, Protocols/ABCs | Observer Pattern, Decorator Pattern | [Sample Solution](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/03_notification_engine_solution.md) |
| **Challenge 4** | Multi-Tiered LRU Cache with TTL | Level 4 (Medium) | Custom Data Structures in OOP, Magic Methods (`__getitem__`, `__setitem__`), Thread Safety | Adapter Pattern, Composite Pattern | [Sample Solution](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/04_lru_cache_solution.md) |
| **Challenge 5** | Ride-Sharing Matching & Pricing Engine | Level 5 (Medium-Hard) | State Machine OOP, Complex Domain Modeling, Polymorphic Calculators | State Pattern, Strategy Pattern, Command Pattern | [Sample Solution](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/05_ride_sharing_engine_solution.md) |

---

## 📌 Submission Guidelines & Candidate Expectations
Candidates are expected to submit their resolutions in this directory following the standard template:
- **Submission Template:** [submission_template.md](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/submission_template.md)
- **Full Reference Solution (Challenge 1):** [01_rate_limiter_solution.md](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/01_rate_limiter_solution.md)
- **Full Reference Solution (Challenge 2):** [02_payment_router_solution.md](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/02_payment_router_solution.md)
- **Full Reference Solution (Challenge 3):** [03_notification_engine_solution.md](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/03_notification_engine_solution.md)
- **Full Reference Solution (Challenge 4):** [04_lru_cache_solution.md](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/04_lru_cache_solution.md)
- **Full Reference Solution (Challenge 5):** [05_ride_sharing_engine_solution.md](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/05_ride_sharing_engine_solution.md)





---

## Challenge 1: In-Memory API Rate Limiter System

### 1. Definition of Question
Design and implement a clean, extensible, and thread-safe **In-Memory Rate Limiter Framework** in Python. The system must allow client services to enforce rate limits per client identifier (e.g., `user_id`, `api_key`, or `IP_address`). The design must support multiple rate-limiting algorithms (e.g., Token Bucket, Sliding Window Counter) interchangeably without modifying client-facing gateway code.

### 2. Real-World Scenario
You are building an edge API gateway component at a SaaS startup (similar to Cloudflare or Stripe API Gateway). Customers subscribe to different API pricing tiers:
- **Free Tier:** 10 requests / minute
- **Pro Tier:** 100 requests / minute
- **Enterprise Tier:** 1000 requests / minute

If a customer exceeds their limit, the system must immediately reject incoming requests with an HTTP 429 (Too Many Requests) equivalent response, while keeping accurate metrics on allowed vs throttled requests. The gateway team needs to be able to plug in new rate-limiting algorithms (like Fixed Window or Leaky Bucket) in the future without changing the core middleware logic.

### 3. Definition of Success
A successful candidate design must demonstrate:
1. **Clear Abstraction:** A well-defined abstract interface (`RateLimiterStrategy`) using Python's `abc` module.
2. **Encapsulation:** Internal state (token counts, timestamps, locks) hidden behind protected/private attributes and accessed through property methods or explicit interface contracts.
3. **Pythonic Idioms:** Proper utilization of magic methods like `__call__` (making instances callable as middleware/decorators) and `__repr__` for debug visibility.
4. **Algorithmic Correctness:** Proper state mutation during rate limit evaluation (e.g., token replenishment based on elapsed time without running background infinite threads).
5. **Clean Composition:** A `RateLimiterManager` or `RateLimiterRegistry` that coordinates client buckets and maps clients to their configured tier rules.

---

### 4. Detailed Requirements

#### 4.1 Functional Requirements
1. **Check & Consume Request:** Given a `client_id`, evaluate whether a request is allowed (`allow_request(client_id: str) -> RateLimitResult`).
2. **Rate Limit Result Metadata:** Return a structured response object (`RateLimitResult`) containing:
   - `is_allowed: bool`
   - `tokens_remaining: int`
   - `reset_after_seconds: float`
3. **Pluggable Algorithms:** Implement at least two distinct algorithms:
   - **Token Bucket Algorithm:** Refills tokens smoothly over time based on a fill rate (`capacity`, `refill_rate_per_sec`).
   - **Sliding Window Counter Algorithm:** Tracks request timestamps within a moving time window (`max_requests`, `window_size_seconds`).
4. **Per-Client Bucket Allocation:** The rate limiter manager must dynamically instantiate or retrieve individual bucket instances for each unique `client_id` lazily upon first request.

#### 4.2 Core Domain Models & Class Diagram Guidance

```
                    +-----------------------------+
                    |    <<Abstract Base>>        |
                    |   RateLimiterStrategy       |
                    +-----------------------------+
                    | + is_allowed(client_id): ...|
                    +--------------+--------------+
                                   ^
                                   |
           +-----------------------+-----------------------+
           |                                               |
+----------+--------------------+               +----------+--------------------+
|  TokenBucketRateLimiter       |               | SlidingWindowRateLimiter       |
+-------------------------------+               +-------------------------------+
| - capacity: int               |               | - max_requests: int           |
| - refill_rate: float          |               | - window_seconds: float       |
| - buckets: dict[str, Bucket]  |               | - logs: dict[str, deque]      |
+-------------------------------+               +-------------------------------+
```

#### 4.3 Python OOP Concepts & Best Practices Checklist
- [ ] **`abc.ABC` & `@abstractmethod`**: Define `RateLimiterStrategy` base class.
- [ ] **Data Classes (`@dataclass(frozen=True)`)**: Represent immutable value objects like `RateLimitResult` and `RateLimitConfig`.
- [ ] **Dunder Methods (`__call__`, `__repr__`)**: Make the manager callable as a function/decorator: `is_allowed = limiter(client_id)`.
- [ ] **Encapsulation (`_attr` / `@property`)**: Prevent direct external mutation of internal bucket states.
- [ ] **Clean Separation of Concerns**: Keep bucket algorithm math separate from multi-tenant client routing.

---

### 5. Sample Usage & Verification Contract

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
import time

@dataclass(frozen=True)
class RateLimitResult:
    is_allowed: bool
    remaining_tokens: int
    reset_after_seconds: float

class RateLimiterStrategy(ABC):
    @abstractmethod
    def allow_request(self, client_id: str) -> RateLimitResult:
        """Evaluates rate limit for the given client_id."""
        pass

# Example Candidate Instantiation & Execution:
# limiter = TokenBucketLimiter(capacity=5, refill_rate_per_sec=1.0)
# result = limiter.allow_request(client_id="user_123")
# assert result.is_allowed == True
```

---

## Challenge 2: Multi-Acquirer Payment Gateway Router

### 1. Definition of Question
Design an extensible, fault-tolerant **Payment Gateway Orchestrator & Router** in Python. The system must process checkout transactions by dynamically choosing the optimal payment acquirer (e.g., Stripe, PayPal, Adyen) based on routing rules (such as transaction currency, payment method, success rates, and processing fees), while providing automatic failover fallback if a primary gateway fails or experiences downtime.

### 2. Real-World Scenario
In e-commerce platforms (like Shopify or Razorpay Hyperswitch), relying on a single payment gateway creates a single point of failure and high transaction fees. 
- If a user pays via **UPI in INR**, routing through **Razorpay** incurs 0% fee with 98% success rate.
- If a user pays via **Credit Card in USD**, routing through **Stripe** has lower international exchange fees than PayPal.
- If **Stripe** goes down (returns network timeout or 5xx), the payment orchestrator must instantly retry the transaction against **Adyen** (fallback acquirer) without double-charging the customer or failing the checkout experience.

### 3. Definition of Success
A successful candidate design must demonstrate:
1. **Polymorphic Acquirer Abstraction:** A unified `PaymentGateway` abstract base class defining standard payment operations (`process_payment`, `refund`, `health_check`).
2. **Strategy Pattern for Smart Routing:** Pluggable routing strategies (`LowestFeeRoutingStrategy`, `PriorityFallbackRoutingStrategy`, `SuccessRateRoutingStrategy`) decoupled from the checkout execution service.
3. **Custom Python Exception Hierarchy:** Explicit custom exceptions (`PaymentException`, `GatewayUnavailableException`, `TransactionDeclinedException`) to trigger fallback behavior deterministically.
4. **Immutability & Safety:** Use of `@dataclass(frozen=True)` for `PaymentRequest` and `PaymentResponse` to guarantee audit trail integrity.
5. **Gateway Registry & Factory:** Clean dynamic registration mechanism for adding new acquirers without modifying existing router logic (Open/Closed Principle).

---

### 4. Detailed Requirements

#### 4.1 Functional Requirements
1. **Process Transaction:** Accept a `PaymentRequest(transaction_id, amount, currency, payment_method, metadata)` and return a `PaymentResponse(status, gateway_used, transaction_id, error_message)`.
2. **Dynamic Acquirer Selection:** Evaluate configured routing rules to select an ordered list of candidate gateways (e.g., Primary: Stripe, Secondary: Adyen).
3. **Automatic Failover Handling:** 
   - Attempt payment on Primary Gateway.
   - If `GatewayUnavailableException` (network timeout, 503) occurs, catch exception, log warning, and attempt payment on Secondary Gateway.
   - If `TransactionDeclinedException` (e.g., insufficient funds) occurs, **do NOT failover** (business rejection, fail immediately).
4. **Refund Workflow:** Support polymorphic refund execution (`refund(transaction_id, amount)`) directed to the specific gateway that successfully processed the original charge.

#### 4.2 Core Domain Models & Class Diagram Guidance

```
                       +----------------------------------+
                       |        <<Abstract Base>>         |
                       |         PaymentGateway           |
                       +----------------------------------+
                       | + process(request): Response     |
                       | + refund(tx_id, amount): Response|
                       | + is_healthy(): bool             |
                       +----------------+-----------------+
                                        ^
                                        |
     +----------------------------------+----------------------------------+
     |                                  |                                  |
+----+-------------------+    +---------+-----------+    +-----------------+-----------------+
|  StripePaymentGateway  |    | PayPalPaymentGateway|    | AdyenPaymentGateway               |
+------------------------+    +---------------------+    +-----------------------------------+
| - api_key: str         |    | - client_secret: str|    | - merchant_account: str           |
+------------------------+    +---------------------+    +-----------------------------------+

                       +----------------------------------+
                       |        <<Abstract Base>>         |
                       |       PaymentRoutingStrategy     |
                       +----------------------------------+
                       | + select_gateways(...): list     |
                       +----------------+-----------------+
                                        ^
                                        |
     +----------------------------------+----------------------------------+
     |                                                                     |
+----+--------------------------------+             +----------------------+--------------------+
| PriorityFallbackRoutingStrategy     |             | LowestFeeRoutingStrategy                  |
+-------------------------------------+             +-------------------------------------------+
```

#### 4.3 Python OOP Concepts & Best Practices Checklist
- [ ] **Custom Exception Hierarchy**: Inherit from `Exception` (e.g. `PaymentException` -> `GatewayUnavailableException`).
- [ ] **Data Validation & Enums**: Use `enum.Enum` for `PaymentMethod` (CREDIT_CARD, UPI, NETBANKING) and `TransactionStatus` (SUCCESS, FAILED, PENDING).
- [ ] **Interface Segregation**: Keep gateway management separate from strategy calculation.
- [ ] **Polymorphic Execution**: Client calls `.process(request)` without knowing which underlying acquirer SDK is processing the request.

---

### 5. Sample Usage & Verification Contract

```python
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional

class PaymentMethod(Enum):
    CREDIT_CARD = "CREDIT_CARD"
    UPI = "UPI"
    NET_BANKING = "NET_BANKING"

class TransactionStatus(Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"

@dataclass(frozen=True)
class PaymentRequest:
    transaction_id: str
    amount: float
    currency: str
    payment_method: PaymentMethod

@dataclass(frozen=True)
class PaymentResponse:
    transaction_id: str
    status: TransactionStatus
    gateway_used: str
    error_message: Optional[str] = None

# Example Candidate Instantiation & Execution:
# router = PaymentRouter(strategy=PriorityFallbackStrategy())
# router.register_gateway("stripe", StripeGateway(api_key="pk_test_..."))
# router.register_gateway("adyen", AdyenGateway(merchant_account="acct_..."))
# response = router.checkout(request)
# assert response.status == TransactionStatus.SUCCESS
```

---

## Challenge 3: Pluggable Multi-Channel Event Notification Engine

### 1. Definition of Question
Design an extensible, event-driven **Multi-Channel Notification Dispatcher** in Python. The system must process system events (e.g., `OrderPlaced`, `PasswordReset`, `SecurityAlert`) and deliver targeted notifications across various communication channels (Email, SMS, Push Notification, Webhook). The design must support dynamic channel subscription (Observer Pattern) and composable delivery behaviors like automatic retries, rate-limiting, and audit logging without modifying core channel implementation code (Decorator Pattern).

### 2. Real-World Scenario
In modern cloud architectures (e.g., Uber or Airbnb), when an order is placed or a trip completes, multiple notification channels are triggered depending on user preferences and alert severity:
- **Critical Security Alerts** trigger **SMS + Email + Push Notification** immediately.
- **Promotional Marketing Events** trigger **Push Notification** only if the user hasn't opted out.
- External webhook integrations need **Exponential Backoff Retries** on HTTP 5xx errors.
- Security compliance requires **Audit Logging** on every outgoing dispatch.

The notification framework must allow platform engineers to add a new channel (e.g., WhatsApp or Slack) by implementing a single interface, and wrap any channel with retries or logging using clean OOP decorators.

### 3. Definition of Success
A successful candidate design must demonstrate:
1. **Observer / Pub-Sub Pattern:** An `EventManager` / `NotificationPublisher` that allows channel subscribers to register for specific event types.
2. **Decorator Pattern for Cross-Cutting Concerns:** Wrap concrete channel instances with decorators (e.g., `RetryNotificationDecorator`, `AuditLogDecorator`) to add behavior dynamically.
3. **Template Method Pattern:** A standardized `NotificationChannel` base class or workflow method that enforces `compile_payload() -> validate_recipient() -> send() -> log_metrics()`.
4. **User Preference & Filtering:** A mechanism to evaluate recipient preferences before dispatching.
5. **Decoupled Event Payload Domain Models:** Use of dataclasses for `NotificationEvent` and `MessagePayload`.

---

### 4. Detailed Requirements

#### 4.1 Functional Requirements
1. **Publish Event:** `publish(event: NotificationEvent)` triggers dispatch to all registered and eligible notification channels for that event topic.
2. **Channel Abstraction:** Each channel (e.g., `EmailChannel`, `SMSChannel`, `PushChannel`) implements `send(payload: MessagePayload) -> DeliveryStatus`.
3. **Decorator Enhancement:**
   - **`RetryDecorator`**: Retries `send()` up to $N$ times if transient failures occur before raising a `DeliveryFailedException`.
   - **`AuditLogDecorator`**: Intercepts `send()`, records timestamps, latency, and status to an audit log store before and after execution.
4. **Channel Registry & Topic Subscription:** Support runtime registration of channels to specific event types: `subscribe(event_type: str, channel: NotificationChannel)`.

#### 4.2 Core Domain Models & Class Diagram Guidance

```
                    +------------------------------------+
                    |         <<Abstract Base>>          |
                    |        NotificationChannel         |
                    +------------------------------------+
                    | + send(payload): DeliveryStatus    |
                    +-----------------+------------------+
                                      ^
                                      |
         +----------------------------+----------------------------+
         |                                                         |
+--------+--------------------------+            +-----------------+--------------------------+
|      EmailChannel / SMSChannel    |            |       AbstractChannelDecorator           |
+-----------------------------------+            +------------------------------------------+
| - provider_client: SDK            |            | - wrapped_channel: NotificationChannel   |
+-----------------------------------+            +--------------------+---------------------+
                                                                      ^
                                                                      |
                                             +------------------------+------------------------+
                                             |                                                 |
                                +------------+----------------------+           +--------------+----------------------+
                                |      RetryDecorator               |           |     AuditLogDecorator                |
                                +-----------------------------------+           +--------------------------------------+
                                | - max_retries: int                |           | - logger: Logger                     |
                                +-----------------------------------+           +--------------------------------------+
```

#### 4.3 Python OOP Concepts & Best Practices Checklist
- [ ] **Decorator Pattern via OOP Wrapping**: Implement `NotificationChannel` interface inside decorator classes rather than relying solely on function decorators.
- [ ] **Observer Pattern**: Maintain subscriber maps (`dict[str, List[NotificationChannel]]`).
- [ ] **Magic Methods & String Representation**: Define `__str__` and `__repr__` for clean telemetry.
- [ ] **Immutability**: Ensure `NotificationEvent` payload cannot be modified in-flight by subscribers.

---

### 5. Sample Usage & Verification Contract

```python
from dataclasses import dataclass
from typing import Dict, Any

@dataclass(frozen=True)
class NotificationEvent:
    event_id: str
    event_type: str  # e.g., "ORDER_PLACED"
    user_id: str
    data: Dict[str, Any]

@dataclass(frozen=True)
class DeliveryStatus:
    is_success: bool
    channel_name: str
    message_id: str
    error_reason: str = ""

# Example Candidate Instantiation & Execution:
# raw_email_channel = EmailChannel(smtp_host="smtp.sendgrid.com")
# resilient_email_channel = RetryDecorator(AuditLogDecorator(raw_email_channel), max_retries=3)
# 
# dispatcher = NotificationDispatcher()
# dispatcher.subscribe("ORDER_PLACED", resilient_email_channel)
# dispatcher.dispatch(NotificationEvent(event_id="e1", event_type="ORDER_PLACED", user_id="u1", data={...}))
```

---

## Challenge 4: Multi-Tiered In-Memory LRU Cache with TTL

### 1. Definition of Question
Design and build a thread-safe, production-grade **In-Memory Cache (LRU + TTL)** in Python. The cache must manage key-value pairs with a maximum capacity constraint using a Least Recently Used (LRU) eviction algorithm, support per-key Time-To-Live (TTL) expiration, and implement Python’s native container dunder methods (`__getitem__`, `__setitem__`, `__delitem__`, `__contains__`, `__len__`) for an intuitive, Pythonic developer experience.

### 2. Real-World Scenario
High-throughput microservices (like Netflix recommendation engines or financial risk engines) rely on local process-level caches to avoid database roundtrips. 
- Items stored in cache have varying lifetimes: session tokens expire in 15 minutes (`ttl_seconds=900`), whereas static configuration values live indefinitely (`ttl_seconds=None`).
- Memory is finite (e.g., maximum 10,000 items). When full, accessing or adding an item must re-order elements, evicting the least recently accessed non-expired item in $O(1)$ time complexity.
- Application code should treat the cache instance like a standard Python dictionary: `value = cache["key"]` or `cache["key"] = value`, while background thread-safety is handled seamlessly under the hood.

### 3. Definition of Success
A successful candidate design must demonstrate:
1. **$O(1)$ LRU Data Structure Design:** Object-oriented construction of a Doubly Linked List (`Node` object containing `key`, `val`, `prev`, `next`, `expiry_timestamp`) combined with a hash table (`dict[key, Node]`). Candidates should avoid relying solely on `collections.OrderedDict` to prove data structure OOP mastery.
2. **Pythonic Container Emulation:** Full implementation of Python container protocols (`__getitem__`, `__setitem__`, `__delitem__`, `__contains__`, `__len__`, `__iter__`).
3. **Lazy & Active Expiration Strategy:** Lazy eviction when accessing expired keys on `__getitem__`, plus explicit `cleanup_expired()` mechanics.
4. **Thread Safety via Synchronization:** Thread safety using `threading.RLock()` protecting critical state operations.
5. **Pluggable Eviction Strategy (Strategy Pattern):** Decouple cache storage from the eviction decision strategy (`EvictionStrategy` interface with `LRUEvictionStrategy` and `LFUEvictionStrategy`).

---

### 4. Detailed Requirements

#### 4.1 Functional Requirements
1. **Set Key:** `put(key, value, ttl_seconds=None)` or `cache[key] = value` stores item. If capacity exceeded, evicts LRU item.
2. **Get Key:** `get(key, default=None)` or `cache[key]` returns value. If key is expired or missing, raises `KeyError` (for `__getitem__`) or returns `default` (for `get()`). Moves accessed key to Most Recently Used (MRU) head.
3. **Delete Key:** `del cache[key]` manually removes node and re-links pointers.
4. **Cache Metrics / Telemetry:** Expose `@property` methods for `hit_count`, `miss_count`, `eviction_count`, and `hit_ratio`.

#### 4.2 Core Domain Models & Class Diagram Guidance

```
+------------------------------------+
|               Node                 |
+------------------------------------+
| - key: Any                         |
| - value: Any                       |
| - expiry_at: Optional[float]       |
| - prev: Node                       |
| - next: Node                       |
+------------------------------------+

+------------------------------------+               +------------------------------------+
|        DoublyLinkedList            |               |        <<Abstract Base>>           |
+------------------------------------+               |        EvictionStrategy            |
+------------------------------------+               +------------------------------------+
| + add_to_head(node): None          |               | + record_access(node): None        |
| + remove_node(node): None          |               | + evict(hashmap): Node             |
| + move_to_head(node): None         |               +-----------------+------------------+
| + remove_tail(): Node              |                                 ^
+------------------------------------+                                 |
                                                     +-----------------+------------------+
                                                     |        LRUEvictionStrategy         |
                                                     +------------------------------------+
```

#### 4.3 Python OOP Concepts & Best Practices Checklist
- [ ] **Python Container Protocol**: `__getitem__`, `__setitem__`, `__delitem__`, `__contains__`, `__len__`, `__iter__`.
- [ ] **Context Manager Support**: Implement `__enter__` and `__exit__` for thread lock safety or bulk operational atomic blocks.
- [ ] **Memory Management & Reference Safety**: Proper nullification of unlinked pointers in custom doubly linked list nodes to allow Python GC to collect detached nodes.
- [ ] **Property Decorators**: `@property` for dynamic statistics metrics calculation.

---

### 5. Sample Usage & Verification Contract

```python
import time
from typing import Optional, Any

# Candidate implementation expected usage:
# cache = CacheEngine(capacity=2, eviction_strategy=LRUEvictionStrategy())
# 
# cache["session_1"] = "user_data_a"
# cache["session_2"] = "user_data_b"
# 
# print(cache["session_1"]) # Access session_1 -> makes it MRU
# cache["session_3"] = "user_data_c" # Evicts LRU (session_2)
# 
# assert "session_2" not in cache
# assert len(cache) == 2
```

---

## Challenge 5: Ride-Sharing Dispatch & Dynamic Fare Calculation Engine

### 1. Definition of Question
Design an enterprise-grade **Ride-Sharing Dispatch & Pricing Platform** (Uber / Lyft Lite) in Python. The system must manage trip lifecycles using an object-oriented State Machine (State Pattern), dynamically calculate fares using composable pricing strategies (Strategy Pattern), match riders with available nearby drivers, and enforce strict domain state invariants across complex trip state transitions.

### 2. Real-World Scenario
In high-concurrency mobility platforms like Uber, a trip request evolves through strict operational states:
1. `REQUESTED` -> 2. `DRIVER_ASSIGNED` -> 3. `DRIVER_ARRIVED` -> 4. `IN_TRIP` -> 5. `COMPLETED` (or `CANCELLED` at allowed stages).

Invalid transitions (e.g., trying to complete a ride before it starts, or canceling after completion) must raise domain state exceptions (`InvalidStateTransitionException`). Fares must be dynamically computed taking into account:
- Distance & Duration base charges.
- Real-time demand Surge Multipliers (e.g., 1.5x during rain/rush hour).
- Ride Tier multipliers (UberX vs UberBlack vs Pool).
- Promo codes & rider loyalty discounts.

### 3. Definition of Success
A successful candidate design must demonstrate:
1. **State Pattern for Trip Lifecycle:** An abstract `TripState` class with concrete state subclasses (`RequestedState`, `InTripState`, `CompletedState`) that enforce valid transitions and handle state-specific actions.
2. **Strategy Pattern for Fare Computation:** A composable `FareCalculator` accepting multiple `PricingStrategy` components (e.g., `BasePriceStrategy`, `SurgePricingStrategy`, `DiscountStrategy`).
3. **Rich Domain Entities vs Anemic Models:** `Trip`, `Driver`, and `Rider` entities with encapsulated behavior (e.g., `driver.accept_trip()`, `trip.start_ride()`, `driver.update_location()`) rather than treating entities as plain data bags.
4. **Spatial Matching Strategy:** Abstract matching interface (`DriverMatchingStrategy`) allowing Nearest-Driver or Rating-Weighted matching algorithms.
5. **Event / Observer Integration:** Dispatching domain events (`TripStateChangedEvent`) when trip state mutates to notify riders/drivers.

---

### 4. Detailed Requirements

#### 4.1 Functional Requirements
1. **Create Trip Request:** Rider calls `request_trip(pickup_loc, drop_loc, ride_type)` -> returns `Trip` in `REQUESTED` state.
2. **Match & Assign Driver:** Matching engine evaluates active available drivers, selects best match based on `DriverMatchingStrategy`, and transitions `Trip` state to `DRIVER_ASSIGNED`.
3. **Trip Execution State Workflow:**
   - `driver_arrived()` -> state changes to `DRIVER_ARRIVED`.
   - `start_trip()` -> state changes to `IN_TRIP`, records start timestamp.
   - `end_trip()` -> state changes to `COMPLETED`, computes final fare via `FareCalculator`.
   - `cancel_trip()` -> state changes to `CANCELLED` (applies cancellation fee if canceled after driver arrived).
4. **Dynamic Fare Estimation & Final Billing:** Support fare estimate before booking and final settlement calculation upon completion.

#### 4.2 Core Domain Models & Class Diagram Guidance

```
                    +------------------------------------+
                    |         <<Abstract Base>>          |
                    |             TripState              |
                    +------------------------------------+
                    | + assign_driver(trip, driver): ... |
                    | + start_ride(trip): ...            |
                    | + end_ride(trip): ...              |
                    | + cancel(trip): ...                |
                    +-----------------+------------------+
                                      ^
                                      |
     +-------------------+------------+------------+-------------------+
     |                   |                         |                   |
+----+-------------+ +---+-------------------+ +---+-------------+ +---+---------------+
|  RequestedState  | | DriverAssignedState   | |   InTripState   | | CompletedState    |
+------------------+ +-----------------------+ +-----------------+ +-------------------+

                    +------------------------------------+
                    |         <<Abstract Base>>          |
                    |          PricingStrategy           |
                    +------------------------------------+
                    | + calculate(trip, base): float     |
                    +-----------------+------------------+
                                      ^
                                      |
         +----------------------------+----------------------------+
         |                                                         |
+--------+--------------------------+            +-----------------+--------------------------+
|      SurgePricingStrategy         |            |      PromotionDiscountStrategy           |
+-----------------------------------+            +------------------------------------------+
```

#### 4.3 Python OOP Concepts & Best Practices Checklist
- [ ] **State Pattern Implementation**: State objects hold reference to `Trip` context and mutate `trip._state`.
- [ ] **Enum State Guarding**: Use `enum.Enum` for `TripStatus` and `RideTier` (UBER_X, UBER_BLACK, POOL).
- [ ] **Data Immutability for Spatial Coordinates**: Use `@dataclass(frozen=True)` for `Location(latitude, longitude)`.
- [ ] **Domain Exception Handling**: Custom exceptions (`InvalidTripStateException`, `NoDriversAvailableException`).

---

### 5. Sample Usage & Verification Contract

```python
from dataclasses import dataclass
from enum import Enum

class RideTier(Enum):
    UBER_X = 1.0
    UBER_BLACK = 2.0

@dataclass(frozen=True)
class Location:
    latitude: float
    longitude: float

# Candidate implementation expected usage:
# rider = Rider(id="r1", name="Alice")
# driver = Driver(id="d1", name="Bob", location=Location(12.97, 77.59), tier=RideTier.UBER_X)
# 
# dispatcher = DispatchEngine(matching_strategy=NearestDriverStrategy(), pricing_engine=FareCalculator())
# trip = dispatcher.request_trip(rider, pickup=Location(12.97, 77.59), dropoff=Location(12.99, 77.61), tier=RideTier.UBER_X)
# 
# trip.assign_driver(driver)
# trip.start_ride()
# final_fare = trip.end_ride()
# print(f"Trip completed. Total Fare: ${final_fare:.2f}")
```

---

## ⏭️ Next Recommended Topics / Learning Path

Based on the LLD Challenge problem statements suite covered here, proceed to:

1. **[Submission Template](submission_template.md)**  
   *Why Next:* Learn how to structure and present your resolution for live text-editor technical interview rounds.
2. **[Sample Solution: Challenge 1 Rate Limiter](solutions/01_rate_limiter_solution.md)**  
   *Why Next:* Review an exemplary Senior Staff reference implementation for Challenge 1.
3. **[Design Patterns Suite](../design_patterns/README.md)**  
   *Why Next:* Review structural and behavioral design patterns to apply during LLD problem solving.

