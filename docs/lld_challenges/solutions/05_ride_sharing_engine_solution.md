# Candidate LLD Resolution: Challenge 5 - Ride-Sharing Dispatch & Dynamic Fare Calculation Engine

> **Executable Python File:** [`05_ride_sharing_engine_solution.py`](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/05_ride_sharing_engine_solution.py)

---

## 👨‍💻 Candidate Metadata
- **Candidate Name:** Senior Engineering Candidate (Sample Solution)
- **Challenge Number & Title:** Challenge 5: Ride-Sharing Dispatch & Dynamic Fare Calculation Engine (Uber/Lyft Lite)
- **Target Timebox:** 60 Minutes
- **Submission Date:** 2026-08-11

---

## 1. Requirements Clarification & Scope Invariants

### 1.1 In-Scope Functional Requirements
1. **State Machine Trip Lifecycle:** Enforce strict operational state transitions (`REQUESTED` $\rightarrow$ `DRIVER_ASSIGNED` $\rightarrow$ `DRIVER_ARRIVED` $\rightarrow$ `IN_TRIP` $\rightarrow$ `COMPLETED` / `CANCELLED`) using the State Pattern.
2. **Dynamic Fare Calculation:** Composable `FareCalculator` evaluating distance, time duration, `RideTier` multipliers, and real-time demand `SurgePricingStrategy`.
3. **Spatial Driver Matching:** Abstract `DriverMatchingStrategy` finding available nearby drivers (e.g. `NearestDriverStrategy`).
4. **Domain Invariant Protection:** Block illegal state operations by raising custom `InvalidStateTransitionException`.

### 1.2 Out-of-Scope / Non-Goals
- Geohash spatial index partitioning (focus is spatial distance calculations and OOP state patterns).

---

## 2. System Architecture & Class Structure

### 2.1 Domain Class Hierarchy (ASCII Diagram)

```
                    +------------------------------------+
                    |         <<Abstract Base>>          |
                    |             TripState              |
                    +------------------------------------+
                    | + assign_driver(trip, driver)      |
                    | + driver_arrived(trip)             |
                    | + start_trip(trip)                 |
                    | + end_trip(trip): float            |
                    | + cancel(trip)                     |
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
                    | + compute_multiplier(trip): float  |
                    +-----------------+------------------+
                                      ^
                                      |
                         +------------+------------+
                         |                         |
            +------------+------------+ +----------+------------------+
            |   SurgePricingStrategy  | | PromotionDiscountStrategy   |
            +-------------------------+ +-----------------------------+
```

---

## 3. Complete Python Implementation

Refer to the full, executable standalone file: **[`05_ride_sharing_engine_solution.py`](file:///Users/sid/Siddhant/Dockyard/python-apps/basic-crud/docs/lld_challenges/solutions/05_ride_sharing_engine_solution.py)**

---

## 4. Verification & Self-Executing Test Suite

Run test suite via terminal:
```bash
python3 docs/lld_challenges/solutions/05_ride_sharing_engine_solution.py
```

---

## 5. Design Tradeoffs & Scalability Analysis

### 5.1 Complexity Analysis
- **Time Complexity:**
  - `request_trip()`: $O(D)$ where $D$ is the number of active drivers evaluated during spatial distance sorting.
  - State transitions (`start_ride()`, `end_ride()`): $O(1)$ constant time.
- **Space Complexity:** $O(T + D)$ memory overhead for active trips $T$ and registered drivers $D$.

### 5.2 Tradeoffs & Engineering Decisions
1. **State Pattern Objects vs Enum Status Flags:**
   - *Decision:* Implemented `TripState` abstract class hierarchy with explicit state transition handlers.
   - *Tradeoff:* Requires polymorphic state object instantiation, but completely eliminates fragile `if trip.status == ...` conditional blocks across domain methods.

---

## ⏭️ Next Recommended Topics / Learning Path

1. **[Design Patterns: State Pattern](../../design_patterns/04_behavioral_patterns.md#4-state-pattern)**  
   *Why Next:* Review task and entity state machine patterns in Python backends.
2. **[Design Patterns: 08. DDD & Clean Architecture](../../design_patterns/08_ddd_and_clean_architecture.md)**  
   *Why Next:* Deepen understanding of Rich Domain Entities, Aggregates, and Bounded Contexts.
