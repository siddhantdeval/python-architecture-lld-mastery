# Candidate LLD Resolution: Challenge 2 - Multi-Acquirer Payment Gateway Router

> **Executable Python File:** [`02_payment_router_solution.py`](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/02_payment_router_solution.py)

---

## 👨‍💻 Candidate Metadata
- **Candidate Name:** Senior Engineering Candidate (Sample Solution)
- **Challenge Number & Title:** Challenge 2: Multi-Acquirer Payment Gateway Router System
- **Target Timebox:** 45 Minutes
- **Submission Date:** 2026-08-11

---

## 1. Requirements Clarification & Scope Invariants

### 1.1 In-Scope Functional Requirements
1. **Multi-Acquirer Payment Execution:** Process payments across multiple acquirers (`Stripe`, `PayPal`, `Adyen`, `Razorpay`).
2. **Dynamic Routing Strategy:** Pluggable strategy engine to order candidate gateways based on processing fees, success rates, or custom priority rules (`LowestFeeRoutingStrategy`, `PriorityFallbackRoutingStrategy`).
3. **Automatic Outage Failover:** Catch `GatewayUnavailableException` (network timeouts, HTTP 5xx) and failover to the next candidate acquirer automatically.
4. **Deterministic Decline Guard:** Do **NOT** failover when a transaction is declined due to user error (`TransactionDeclinedException` e.g., insufficient funds).
5. **Polymorphic Acquirer Interface:** Unified `PaymentGateway` base class exposing `process_payment()`, `refund()`, and `is_healthy()` probes.

### 1.2 Out-of-Scope / Non-Goals
- Real-time 3D-Secure OTP user browser redirects (focus is core backend routing & failover).
- Merchant bank settlement reconciliation workflows.

### 1.3 Key Assumptions & Edge Cases
- **Auditing Immutability:** `PaymentRequest` and `PaymentResponse` are frozen dataclasses (`@dataclass(frozen=True)`) to ensure historical logs cannot be tampered with.
- **Failover Exhaustion:** If all acquirers are unhealthy or fail, returns `PaymentResponse` with `TransactionStatus.FAILED` and details.

---

## 2. System Architecture & Class Structure

### 2.1 Domain Class Hierarchy (ASCII Diagram)

```
                       +----------------------------------+
                       |        <<Abstract Base>>         |
                       |         PaymentGateway           |
                       +----------------------------------+
                       | + process_payment(req): Response |
                       | + is_healthy(): bool             |
                       +----------------+-----------------+
                                        ^
                                        |
     +----------------------------------+----------------------------------+
     |                                  |                                  |
+----+-------------------+    +---------+-----------+    +-----------------+-----------------+
|  StripePaymentGateway  |    | AdyenPaymentGateway |    |  RazorpayPaymentGateway           |
+------------------------+    +---------------------+    +-----------------------------------+

                       +----------------------------------+
                       |        <<Abstract Base>>         |
                       |         RoutingStrategy          |
                       +----------------------------------+
                       | + sort_gateways(list, req): list |
                       +----------------+-----------------+
                                        ^
                                        |
     +----------------------------------+----------------------------------+
     |                                                                     |
+----+--------------------------------+             +----------------------+--------------------+
|   LowestFeeRoutingStrategy          |             |   PriorityFallbackRoutingStrategy         |
+-------------------------------------+             +-------------------------------------------+

                                        ^
                                        | Uses Composition
+---------------------------------------+-------------------------------------------------------+
|                                      PaymentRouter                                            |
+-----------------------------------------------------------------------------------------------+
| - _strategy: RoutingStrategy                                                                  |
| - _gateways: Dict[str, PaymentGateway]                                                        |
+-----------------------------------------------------------------------------------------------+
| + register_gateway(gateway: PaymentGateway): None                                             |
| + checkout(request: PaymentRequest): PaymentResponse                                          |
+-----------------------------------------------------------------------------------------------+
```

### 2.2 Core Responsibilities & Design Patterns Used

| Entity / Class Name | Responsibilities | Python OOP / Design Pattern |
| :--- | :--- | :--- |
| `PaymentGateway` | Polymorphic abstraction for payment gateways | Abstract Base Class (`abc.ABC`) |
| `GatewayUnavailableException` | Signifies network timeout / outage (triggers failover) | Custom Exception Hierarchy |
| `TransactionDeclinedException` | Signifies bank card rejection (halts failover) | Custom Exception Hierarchy |
| `RoutingStrategy` | Interface for dynamic acquirer ordering | Strategy Pattern |
| `PaymentRouter` | Manages acquirer registrations, executes checkout & failover | Orchestrator / Facade Pattern |

---

## 3. Complete Python Implementation

Refer to the full, executable standalone file: **[`02_payment_router_solution.py`](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/02_payment_router_solution.py)**

```python
"""
Python LLD Solution: Challenge 2 - Multi-Acquirer Payment Gateway Router System
See 02_payment_router_solution.py for runnable code with logging and assertions.
"""
```

---

## 4. Verification & Self-Executing Test Suite

```python
def run_test_suite():
    # 1. Test Lowest Fee Routing & Healthy Filter
    # 2. Test Gateway Outage & Automatic Failover
    # 3. Test Card Decline (No Failover)
    pass
```

Run test suite via terminal:
```bash
python3 docs/lld_challenges/solutions/02_payment_router_solution.py
```

---

## 5. Design Tradeoffs & Scalability Analysis

### 5.1 Complexity Analysis
- **Time Complexity:** $O(N \log N)$ for sorting $N$ candidate gateways by fee / priority strategy. $N$ is typically small ($< 10$ gateways), so execution time is effectively $O(1)$.
- **Space Complexity:** $O(N)$ memory overhead for active gateway instances.

### 5.2 Tradeoffs & Engineering Decisions
1. **Explicit Exception Hierarchy vs Status Codes:**
   - *Decision:* Used custom exceptions (`GatewayUnavailableException` vs `TransactionDeclinedException`) to control control-flow deterministically.
   - *Tradeoff:* Requires clean try-except handling in `PaymentRouter.checkout()`, but prevents subtle bug where card declines trigger redundant retries across other acquirers.
2. **Dynamic Strategy Sorting vs Static Circuit Breakers:**
   - *Decision:* Evaluated `g.is_healthy()` during strategy sorting.
   - *Tradeoff:* For production distributed setups, pairing this strategy with an automated sliding-window Circuit Breaker (e.g., PyBreaker) prevents calling unresponsive gateways altogether during severe outages.

---

## ⏭️ Next Recommended Topics / Learning Path

Based on the Payment Gateway Router sample solution completed here, proceed to:

1. **[00. Problem Statements: Challenge 3 Pluggable Notification Engine](../00_problem_statements.md#challenge-3-pluggable-multi-channel-event-notification-engine)**  
   *Why Next:* Move to Challenge 3 in the LLD progression suite to practice Observer & Decorator patterns.
2. **[Design Patterns: Strategy Pattern](../../design_patterns/04_behavioral_patterns.md#1-strategy-pattern)**  
   *Why Next:* Review Strategy Pattern applications in Python backend architectures.
3. **[Design Patterns: 05. Dependency Injection](../../design_patterns/05_dependency_injection.md)**  
   *Why Next:* Learn how to inject `PaymentRouter` into FastAPI controllers using `Depends()`.
