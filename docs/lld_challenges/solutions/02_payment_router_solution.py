"""
Python LLD Solution: Challenge 2 - Multi-Acquirer Payment Gateway Router System
Author: Senior Engineering Candidate
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional
import time
import logging

# Set up logger
logger = logging.getLogger("PaymentRouter")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


# ============================================================================
# 1. Enums & Value Objects (Dataclasses)
# ============================================================================

class PaymentMethod(Enum):
    CREDIT_CARD = "CREDIT_CARD"
    UPI = "UPI"
    NET_BANKING = "NET_BANKING"


class TransactionStatus(Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    DECLINED = "DECLINED"


@dataclass(frozen=True)
class PaymentRequest:
    transaction_id: str
    amount: float
    currency: str
    payment_method: PaymentMethod
    customer_email: str


@dataclass(frozen=True)
class PaymentResponse:
    transaction_id: str
    status: TransactionStatus
    gateway_used: str
    gateway_reference_id: Optional[str] = None
    error_message: Optional[str] = None
    processing_time_ms: float = 0.0


# ============================================================================
# 2. Custom Domain Exception Hierarchy
# ============================================================================

class PaymentException(Exception):
    """Base domain exception for payment operations."""
    pass


class GatewayUnavailableException(PaymentException):
    """Raised when a gateway experiences network timeout or 5xx server errors (Triggers Failover)."""
    pass


class TransactionDeclinedException(PaymentException):
    """Raised when payment is rejected by bank/user (Do NOT Failover)."""
    pass


# ============================================================================
# 3. Abstract Payment Gateway & Concrete Integrations
# ============================================================================

class PaymentGateway(ABC):
    """Abstract Base Class for all Payment Acquirers."""

    def __init__(self, name: str, fee_percentage: float, success_rate: float):
        self.name = name
        self.fee_percentage = fee_percentage
        self.success_rate = success_rate

    @abstractmethod
    def process_payment(self, request: PaymentRequest) -> PaymentResponse:
        """Processes payment request on the specific acquirer network."""
        pass

    @abstractmethod
    def is_healthy(self) -> bool:
        """Health check probe returning gateway status."""
        pass


class StripePaymentGateway(PaymentGateway):
    def __init__(self, api_key: str, is_unhealthy: bool = False, force_decline: bool = False):
        super().__init__(name="Stripe", fee_percentage=2.9, success_rate=0.98)
        self._api_key = api_key
        self.is_unhealthy = is_unhealthy
        self.force_decline = force_decline

    def is_healthy(self) -> bool:
        return not self.is_unhealthy

    def process_payment(self, request: PaymentRequest) -> PaymentResponse:
        start_time = time.monotonic()

        if self.is_unhealthy:
            raise GatewayUnavailableException("Stripe API gateway connection timed out (HTTP 504).")

        if self.force_decline:
            raise TransactionDeclinedException("Card declined: Insufficient funds.")

        elapsed = (time.monotonic() - start_time) * 1000
        return PaymentResponse(
            transaction_id=request.transaction_id,
            status=TransactionStatus.SUCCESS,
            gateway_used=self.name,
            gateway_reference_id=f"ch_stripe_{request.transaction_id}",
            processing_time_ms=elapsed
        )


class AdyenPaymentGateway(PaymentGateway):
    def __init__(self, merchant_account: str, is_unhealthy: bool = False):
        super().__init__(name="Adyen", fee_percentage=2.1, success_rate=0.95)
        self._merchant_account = merchant_account
        self.is_unhealthy = is_unhealthy

    def is_healthy(self) -> bool:
        return not self.is_unhealthy

    def process_payment(self, request: PaymentRequest) -> PaymentResponse:
        start_time = time.monotonic()

        if self.is_unhealthy:
            raise GatewayUnavailableException("Adyen endpoint unresponsive (HTTP 503).")

        elapsed = (time.monotonic() - start_time) * 1000
        return PaymentResponse(
            transaction_id=request.transaction_id,
            status=TransactionStatus.SUCCESS,
            gateway_used=self.name,
            gateway_reference_id=f"psp_adyen_{request.transaction_id}",
            processing_time_ms=elapsed
        )


class RazorpayPaymentGateway(PaymentGateway):
    def __init__(self, key_id: str):
        super().__init__(name="Razorpay", fee_percentage=1.8, success_rate=0.99)
        self._key_id = key_id

    def is_healthy(self) -> bool:
        return True

    def process_payment(self, request: PaymentRequest) -> PaymentResponse:
        start_time = time.monotonic()
        elapsed = (time.monotonic() - start_time) * 1000
        return PaymentResponse(
            transaction_id=request.transaction_id,
            status=TransactionStatus.SUCCESS,
            gateway_used=self.name,
            gateway_reference_id=f"pay_rzp_{request.transaction_id}",
            processing_time_ms=elapsed
        )


# ============================================================================
# 4. Routing Strategy Interface & Concrete Strategies
# ============================================================================

class RoutingStrategy(ABC):
    """Strategy interface for ordering candidate gateways."""

    @abstractmethod
    def sort_gateways(self, gateways: List[PaymentGateway], request: PaymentRequest) -> List[PaymentGateway]:
        """Returns ordered list of gateways to attempt based on routing rules."""
        pass


class LowestFeeRoutingStrategy(RoutingStrategy):
    """Routes to healthy gateways with the lowest processing fee percentage first."""

    def sort_gateways(self, gateways: List[PaymentGateway], request: PaymentRequest) -> List[PaymentGateway]:
        healthy = [g for g in gateways if g.is_healthy()]
        return sorted(healthy, key=lambda g: g.fee_percentage)


class PriorityFallbackRoutingStrategy(RoutingStrategy):
    """Routes based on predefined priority order (e.g. Razorpay -> Stripe -> Adyen)."""

    def __init__(self, priority_names: List[str]):
        self.priority_names = priority_names

    def sort_gateways(self, gateways: List[PaymentGateway], request: PaymentRequest) -> List[PaymentGateway]:
        gateway_map = {g.name.lower(): g for g in gateways}
        sorted_list = []
        for name in self.priority_names:
            key = name.lower()
            if key in gateway_map and gateway_map[key].is_healthy():
                sorted_list.append(gateway_map[key])
        
        # Append remaining healthy gateways not explicitly listed in priority_names
        for g in gateways:
            if g.is_healthy() and g not in sorted_list:
                sorted_list.append(g)
        return sorted_list


# ============================================================================
# 5. Payment Router Orchestrator
# ============================================================================

class PaymentRouter:
    """
    Core Payment Orchestrator coordinating routing strategies, acquirer execution,
    and automatic failover handling.
    """

    def __init__(self, routing_strategy: RoutingStrategy):
        self._strategy = routing_strategy
        self._gateways: Dict[str, PaymentGateway] = {}

    def register_gateway(self, gateway: PaymentGateway) -> None:
        """Registers a payment acquirer gateway."""
        self._gateways[gateway.name.lower()] = gateway
        logger.info(f"Registered gateway: {gateway.name} (Fee: {gateway.fee_percentage}%)")

    def checkout(self, request: PaymentRequest) -> PaymentResponse:
        """
        Processes checkout request using dynamic routing and automatic failover.
        """
        all_gateways = list(self._gateways.values())
        candidate_gateways = self._strategy.sort_gateways(all_gateways, request)

        if not candidate_gateways:
            logger.error(f"Tx {request.transaction_id}: No healthy payment gateways available!")
            return PaymentResponse(
                transaction_id=request.transaction_id,
                status=TransactionStatus.FAILED,
                gateway_used="None",
                error_message="All payment acquirers are currently unavailable."
            )

        last_error_msg = ""
        for gateway in candidate_gateways:
            logger.info(f"Attempting Tx {request.transaction_id} on Gateway: {gateway.name}")
            try:
                response = gateway.process_payment(request)
                logger.info(f"Tx {request.transaction_id} SUCCESS via {gateway.name}")
                return response

            except GatewayUnavailableException as e:
                logger.warning(f"Gateway {gateway.name} failed: {e}. Initiating failover to next acquirer...")
                last_error_msg = str(e)
                continue  # Failover to next candidate gateway

            except TransactionDeclinedException as e:
                logger.error(f"Tx {request.transaction_id} DECLINED by {gateway.name}: {e}")
                return PaymentResponse(
                    transaction_id=request.transaction_id,
                    status=TransactionStatus.DECLINED,
                    gateway_used=gateway.name,
                    error_message=str(e)
                )

        return PaymentResponse(
            transaction_id=request.transaction_id,
            status=TransactionStatus.FAILED,
            gateway_used="Multiple",
            error_message=f"Failover exhausted all acquirers. Last error: {last_error_msg}"
        )


# ============================================================================
# 6. Verification Test Suite Execution
# ============================================================================

def run_test_suite():
    print("🚀 Starting Payment Router LLD Verification Test Suite...\n")

    # Test Setup Gateways
    stripe_unhealthy = StripePaymentGateway(api_key="sk_test_123", is_unhealthy=True)
    adyen_healthy = AdyenPaymentGateway(merchant_account="acct_adyen_456")
    rzp_healthy = RazorpayPaymentGateway(key_id="rzp_live_789")

    router = PaymentRouter(routing_strategy=LowestFeeRoutingStrategy())
    router.register_gateway(stripe_unhealthy)
    router.register_gateway(adyen_healthy)
    router.register_gateway(rzp_healthy)

    req = PaymentRequest(
        transaction_id="tx_001",
        amount=150.00,
        currency="USD",
        payment_method=PaymentMethod.CREDIT_CARD,
        customer_email="customer@example.com"
    )

    # Test 1: Lowest Fee Selection & Auto-Failover
    print("\n🧪 Test 1: Lowest Fee Selection & Automatic Failover...")
    res = router.checkout(req)
    # Razorpay fee is 1.8% (lowest), Adyen 2.1%, Stripe 2.9% (unhealthy)
    assert res.status == TransactionStatus.SUCCESS
    assert res.gateway_used == "Razorpay"
    print("  ✅ Successfully routed to lowest fee healthy gateway (Razorpay).")

    # Test 2: Primary Gateway Outage & Automatic Fallback
    print("\n🧪 Test 2: Primary Gateway Outage & Automatic Fallback...")
    priority_router = PaymentRouter(
        routing_strategy=PriorityFallbackRoutingStrategy(priority_names=["Stripe", "Adyen", "Razorpay"])
    )
    priority_router.register_gateway(stripe_unhealthy) # Stripe priority 1, but unhealthy
    priority_router.register_gateway(adyen_healthy)    # Adyen priority 2, healthy

    res2 = priority_router.checkout(req)
    assert res2.status == TransactionStatus.SUCCESS
    assert res2.gateway_used == "Adyen"
    print("  ✅ Stripe outage detected, automatically failed over to Adyen.")

    # Test 3: Card Declined (Do NOT Failover)
    print("\n🧪 Test 3: Card Declined Behavior (No Failover)...")
    stripe_declined = StripePaymentGateway(api_key="sk_test_123", is_unhealthy=False, force_decline=True)
    decline_router = PaymentRouter(
        routing_strategy=PriorityFallbackRoutingStrategy(priority_names=["Stripe", "Adyen"])
    )
    decline_router.register_gateway(stripe_declined)
    decline_router.register_gateway(adyen_healthy)

    res3 = decline_router.checkout(req)
    assert res3.status == TransactionStatus.DECLINED
    assert res3.gateway_used == "Stripe"
    print("  ✅ Declined card correctly halted execution without failing over to Adyen.")

    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_test_suite()
