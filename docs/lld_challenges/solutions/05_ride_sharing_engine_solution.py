"""
Python LLD Solution: Challenge 5 - Ride-Sharing Dispatch & Dynamic Fare Calculation Engine
Author: Senior Engineering Candidate
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Dict
import math
import time
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("RideSharingEngine")


# ============================================================================
# 1. Domain Models & Value Objects
# ============================================================================

class RideTier(Enum):
    UBER_X = 1.0
    UBER_BLACK = 2.0
    POOL = 0.75


class TripStatus(Enum):
    REQUESTED = "REQUESTED"
    DRIVER_ASSIGNED = "DRIVER_ASSIGNED"
    DRIVER_ARRIVED = "DRIVER_ARRIVED"
    IN_TRIP = "IN_TRIP"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class Location:
    latitude: float
    longitude: float

    def distance_to(self, other: "Location") -> float:
        """Euclidean distance approximation in kilometers."""
        lat_diff = self.latitude - other.latitude
        lon_diff = self.longitude - other.longitude
        return math.sqrt(lat_diff**2 + lon_diff**2) * 111.0  # Approx 111km per degree


@dataclass
class Rider:
    id: str
    name: str
    rating: float = 5.0


@dataclass
class Driver:
    id: str
    name: str
    location: Location
    tier: RideTier
    is_available: bool = True
    rating: float = 5.0


class DomainException(Exception):
    pass


class InvalidStateTransitionException(DomainException):
    pass


class NoDriversAvailableException(DomainException):
    pass


# ============================================================================
# 2. State Pattern for Trip Lifecycle Transitions
# ============================================================================

class TripState(ABC):
    """Abstract State class enforcing valid trip state transitions."""

    @property
    @abstractmethod
    def status(self) -> TripStatus:
        pass

    def assign_driver(self, trip: "Trip", driver: Driver) -> None:
        raise InvalidStateTransitionException(f"Cannot assign driver in status: {self.status}")

    def driver_arrived(self, trip: "Trip") -> None:
        raise InvalidStateTransitionException(f"Cannot mark arrived in status: {self.status}")

    def start_trip(self, trip: "Trip") -> None:
        raise InvalidStateTransitionException(f"Cannot start trip in status: {self.status}")

    def end_trip(self, trip: "Trip") -> float:
        raise InvalidStateTransitionException(f"Cannot end trip in status: {self.status}")

    def cancel(self, trip: "Trip") -> None:
        raise InvalidStateTransitionException(f"Cannot cancel trip in status: {self.status}")


class RequestedState(TripState):
    @property
    def status(self) -> TripStatus:
        return TripStatus.REQUESTED

    def assign_driver(self, trip: "Trip", driver: Driver) -> None:
        trip.driver = driver
        driver.is_available = False
        trip.set_state(DriverAssignedState())
        logger.info(f"Trip {trip.id}: Driver {driver.name} assigned.")

    def cancel(self, trip: "Trip") -> None:
        trip.set_state(CancelledState())
        logger.info(f"Trip {trip.id} cancelled by rider before driver assignment.")


class DriverAssignedState(TripState):
    @property
    def status(self) -> TripStatus:
        return TripStatus.DRIVER_ASSIGNED

    def driver_arrived(self, trip: "Trip") -> None:
        trip.set_state(DriverArrivedState())
        logger.info(f"Trip {trip.id}: Driver arrived at pickup location.")

    def cancel(self, trip: "Trip") -> None:
        if trip.driver:
            trip.driver.is_available = True
        trip.set_state(CancelledState())
        logger.info(f"Trip {trip.id} cancelled after driver assigned.")


class DriverArrivedState(TripState):
    @property
    def status(self) -> TripStatus:
        return TripStatus.DRIVER_ARRIVED

    def start_trip(self, trip: "Trip") -> None:
        trip.start_time = time.monotonic()
        trip.set_state(InTripState())
        logger.info(f"Trip {trip.id}: Trip started!")

    def cancel(self, trip: "Trip") -> None:
        if trip.driver:
            trip.driver.is_available = True
        trip.set_state(CancelledState())
        logger.info(f"Trip {trip.id} cancelled after driver arrived.")


class InTripState(TripState):
    @property
    def status(self) -> TripStatus:
        return TripStatus.IN_TRIP

    def end_trip(self, trip: "Trip") -> float:
        trip.end_time = time.monotonic()
        if trip.driver:
            trip.driver.is_available = True
            trip.driver.location = trip.dropoff_location  # Driver updated to dropoff loc

        final_fare = trip.fare_calculator.calculate_fare(trip)
        trip.final_fare = final_fare
        trip.set_state(CompletedState())
        logger.info(f"Trip {trip.id}: Trip completed. Final Fare = ${final_fare:.2f}")
        return final_fare


class CompletedState(TripState):
    @property
    def status(self) -> TripStatus:
        return TripStatus.COMPLETED


class CancelledState(TripState):
    @property
    def status(self) -> TripStatus:
        return TripStatus.CANCELLED


# ============================================================================
# 3. Strategy Pattern for Dynamic Pricing & Driver Matching
# ============================================================================

class DriverMatchingStrategy(ABC):
    @abstractmethod
    def find_best_driver(self, pickup: Location, tier: RideTier, drivers: List[Driver]) -> Optional[Driver]:
        pass


class NearestDriverStrategy(DriverMatchingStrategy):
    def find_best_driver(self, pickup: Location, tier: RideTier, drivers: List[Driver]) -> Optional[Driver]:
        available = [d for d in drivers if d.is_available and d.tier == tier]
        if not available:
            return None
        return min(available, key=lambda d: pickup.distance_to(d.location))


class PricingStrategy(ABC):
    @abstractmethod
    def compute_multiplier(self, trip: "Trip") -> float:
        pass


class SurgePricingStrategy(PricingStrategy):
    def __init__(self, surge_multiplier: float = 1.0):
        self.surge_multiplier = surge_multiplier

    def compute_multiplier(self, trip: "Trip") -> float:
        return self.surge_multiplier


class FareCalculator:
    """Calculates trip fare using base rates, distance, and pricing strategy multipliers."""

    BASE_FARE = 3.0
    PER_KM_RATE = 1.5
    PER_MINUTE_RATE = 0.5

    def __init__(self, pricing_strategy: Optional[PricingStrategy] = None):
        self.pricing_strategy = pricing_strategy or SurgePricingStrategy(surge_multiplier=1.0)

    def calculate_fare(self, trip: "Trip") -> float:
        distance_km = trip.pickup_location.distance_to(trip.dropoff_location)
        
        # Calculate duration in minutes (simulated or real elapsed)
        elapsed_sec = (trip.end_time - trip.start_time) if (trip.end_time and trip.start_time) else 60.0
        duration_min = max(1.0, elapsed_sec / 60.0)

        raw_fare = (self.BASE_FARE + (distance_km * self.PER_KM_RATE) + (duration_min * self.PER_MINUTE_RATE))
        tier_multiplier = trip.tier.value
        surge_multiplier = self.pricing_strategy.compute_multiplier(trip)

        return raw_fare * tier_multiplier * surge_multiplier


# ============================================================================
# 4. Core Trip Domain Entity Context
# ============================================================================

class Trip:
    """Rich Domain Entity representing a ride-sharing trip."""

    def __init__(
        self,
        trip_id: str,
        rider: Rider,
        pickup_location: Location,
        dropoff_location: Location,
        tier: RideTier,
        fare_calculator: FareCalculator
    ):
        self.id = trip_id
        self.rider = rider
        self.pickup_location = pickup_location
        self.dropoff_location = dropoff_location
        self.tier = tier
        self.fare_calculator = fare_calculator

        self.driver: Optional[Driver] = None
        self._state: TripState = RequestedState()
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.final_fare: float = 0.0

    @property
    def status(self) -> TripStatus:
        return self._state.status

    def set_state(self, state: TripState) -> None:
        self._state = state

    def assign_driver(self, driver: Driver) -> None:
        self._state.assign_driver(self, driver)

    def driver_arrived(self) -> None:
        self._state.driver_arrived(self)

    def start_ride(self) -> None:
        self._state.start_trip(self)

    def end_ride(self) -> float:
        return self._state.end_trip(self)

    def cancel_ride(self) -> None:
        self._state.cancel(self)


# ============================================================================
# 5. Dispatch Engine Orchestrator
# ============================================================================

class DispatchEngine:
    """Orchestrates rider trip creation and spatial driver matching."""

    def __init__(self, matching_strategy: DriverMatchingStrategy, fare_calculator: FareCalculator):
        self._matching_strategy = matching_strategy
        self._fare_calculator = fare_calculator
        self._active_drivers: List[Driver] = []
        self._trips: Dict[str, Trip] = {}

    def register_driver(self, driver: Driver) -> None:
        self._active_drivers.append(driver)

    def request_trip(self, trip_id: str, rider: Rider, pickup: Location, dropoff: Location, tier: RideTier) -> Trip:
        trip = Trip(trip_id, rider, pickup, dropoff, tier, self._fare_calculator)
        self._trips[trip_id] = trip
        logger.info(f"Rider {rider.name} requested trip {trip_id} ({tier.name})")

        matched_driver = self._matching_strategy.find_best_driver(pickup, tier, self._active_drivers)
        if not matched_driver:
            raise NoDriversAvailableException(f"No available drivers for tier {tier.name} near pickup.")

        trip.assign_driver(matched_driver)
        return trip


# ============================================================================
# 6. Verification Test Suite Execution
# ============================================================================

def run_test_suite():
    print("🚀 Starting Ride-Sharing Dispatch & Pricing Engine LLD Test Suite...\n")

    fare_calc = FareCalculator(pricing_strategy=SurgePricingStrategy(surge_multiplier=1.5))  # 1.5x Surge
    matching_strat = NearestDriverStrategy()
    engine = DispatchEngine(matching_strat, fare_calc)

    # Register Drivers
    d1 = Driver(id="d1", name="Bob", location=Location(12.970, 77.590), tier=RideTier.UBER_X)
    d2 = Driver(id="d2", name="Charlie", location=Location(12.975, 77.595), tier=RideTier.UBER_X)
    engine.register_driver(d1)
    engine.register_driver(d2)

    rider = Rider(id="r1", name="Alice")
    pickup = Location(12.971, 77.591)
    dropoff = Location(12.990, 77.610)

    # Test 1: Trip Request & Nearest Driver Matching
    print("🧪 Test 1: Trip Request & Nearest Driver Matching...")
    trip = engine.request_trip("trip_001", rider, pickup, dropoff, RideTier.UBER_X)
    assert trip.status == TripStatus.DRIVER_ASSIGNED
    assert trip.driver is not None and trip.driver.id == "d1"  # d1 is closer to (12.971, 77.591)
    assert d1.is_available == False
    print("  ✅ Matched nearest driver (Bob).")

    # Test 2: Full State Lifecycle Execution
    print("\n🧪 Test 2: Complete Trip Lifecycle Execution...")
    trip.driver_arrived()
    assert trip.status == TripStatus.DRIVER_ARRIVED

    trip.start_ride()
    assert trip.status == TripStatus.IN_TRIP

    time.sleep(0.05)
    fare = trip.end_ride()
    assert trip.status == TripStatus.COMPLETED
    assert fare > 0.0
    assert d1.is_available == True  # Driver freed up upon trip completion
    print("  ✅ Trip lifecycle executed successfully through all states.")

    # Test 3: Invalid State Transition Guard
    print("\n🧪 Test 3: Invalid State Transition Exception...")
    try:
        trip.start_ride()  # Cannot start an already completed trip!
        assert False, "Should have raised InvalidStateTransitionException"
    except InvalidStateTransitionException as e:
        print(f"  ✅ Invalid transition correctly blocked: {e}")

    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_test_suite()
