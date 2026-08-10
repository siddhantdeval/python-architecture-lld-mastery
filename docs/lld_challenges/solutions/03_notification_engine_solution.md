# Candidate LLD Resolution: Challenge 3 - Pluggable Multi-Channel Event Notification Engine

> **Executable Python File:** [`03_notification_engine_solution.py`](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/03_notification_engine_solution.py)

---

## 👨‍💻 Candidate Metadata
- **Candidate Name:** Senior Engineering Candidate (Sample Solution)
- **Challenge Number & Title:** Challenge 3: Pluggable Multi-Channel Event Notification Engine
- **Target Timebox:** 45 Minutes
- **Submission Date:** 2026-08-11

---

## 1. Requirements Clarification & Scope Invariants

### 1.1 In-Scope Functional Requirements
1. **Observer Pattern Dispatch:** `NotificationDispatcher` allows channels to subscribe/unsubscribe to event topics (`ORDER_PLACED`, `SECURITY_ALERT`) and broadcasts incoming events.
2. **Decorator Pattern Enhancements:** Wrap channels dynamically with `AuditLogDecorator` (telemetry) and `RetryDecorator` (exponential retries on transient errors) without altering channel core logic.
3. **Template Method Pattern:** Enforce standard delivery lifecycle across all base channels (`_validate_recipient() -> _compile_payload() -> _execute_send()`).
4. **Multi-Channel Delivery:** Implement concrete `EmailChannel` and `SMSChannel` components.

### 1.2 Out-of-Scope / Non-Goals
- Kafka/RabbitMQ message broker persistence (focus is process-level event dispatching and OOP decorability).

---

## 2. System Architecture & Class Structure

### 2.1 Domain Class Hierarchy (ASCII Diagram)

```
                    +------------------------------------+
                    |         <<Abstract Base>>          |
                    |        NotificationChannel         |
                    +------------------------------------+
                    | + send(recipient, title, body)...  |
                    +-----------------+------------------+
                                      ^
                                      |
         +----------------------------+----------------------------+
         |                                                         |
+--------+--------------------------+            +-----------------+--------------------------+
|  BaseNotificationChannel (Template) |            |         ChannelDecorator                 |
+-----------------------------------+            +------------------------------------------+
| + send(): DeliveryStatus [Template|            | - _wrapped: NotificationChannel          |
+---------------+-------------------+            +--------------------+---------------------+
                ^                                                     ^
                |                                                     |
     +----------+----------+                             +------------+------------+
     |                     |                             |                         |
+----+-----------+   +-----+----------+         +--------+-----------+    +--------+-----------+
|  EmailChannel  |   |   SMSChannel   |         |  AuditLogDecorator |    |   RetryDecorator   |
+----------------+   +----------------+         +--------------------+    +--------------------+
```

---

## 3. Complete Python Implementation

Refer to the full, executable standalone file: **[`03_notification_engine_solution.py`](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/03_notification_engine_solution.py)**

---

## 4. Verification & Self-Executing Test Suite

Run test suite via terminal:
```bash
python3 docs/lld_challenges/solutions/03_notification_engine_solution.py
```

---

## 5. Design Tradeoffs & Scalability Analysis

### 5.1 Complexity Analysis
- **Time Complexity:** $O(C)$ where $C$ is the number of subscribed channels for a given event topic.
- **Space Complexity:** $O(S \times C)$ where $S$ is topics count and $C$ is registered channels.

### 5.2 Tradeoffs & Engineering Decisions
1. **OOP Decorators vs Python Function Decorators:**
   - *Decision:* Implemented `ChannelDecorator` class hierarchy inheriting from `NotificationChannel`.
   - *Tradeoff:* Enables stateful decorators (e.g., tracking retry count, configurable delay, wrapped instance access) while maintaining exact interface polymorphism.

---

## ⏭️ Next Recommended Topics / Learning Path

1. **[00. Problem Statements: Challenge 4 Multi-Tiered LRU Cache](../00_problem_statements.md#challenge-4-multi-tiered-in-memory-lru-cache-with-ttl)**  
   *Why Next:* Move to Challenge 4 in the LLD progression suite.
2. **[Design Patterns: 04. Behavioral Patterns](../../design_patterns/04_behavioral_patterns.md#2-observer--event-bus-pattern)**  
   *Why Next:* Review Observer & Event Bus pattern details.
