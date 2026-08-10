"""
Python LLD Solution: Challenge 3 - Pluggable Multi-Channel Event Notification Engine
Author: Senior Engineering Candidate
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
import time
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("NotificationEngine")


# ============================================================================
# 1. Domain Models & Value Objects
# ============================================================================

@dataclass(frozen=True)
class NotificationEvent:
    event_id: str
    event_type: str  # e.g., "ORDER_PLACED", "PASSWORD_RESET", "SECURITY_ALERT"
    recipient_id: str
    payload_data: Dict[str, Any]
    timestamp: float = time.time()


@dataclass(frozen=True)
class MessagePayload:
    recipient: str
    title: str
    body: str


@dataclass(frozen=True)
class DeliveryStatus:
    is_success: bool
    channel_name: str
    message_id: str
    attempts: int = 1
    error_reason: Optional[str] = None


class NotificationException(Exception):
    """Base exception for notification delivery errors."""
    pass


class TransientDeliveryException(NotificationException):
    """Raised on temporary channel failures (e.g. HTTP 503, network timeout). Triggers retry."""
    pass


# ============================================================================
# 2. Abstract Channel Interface & Template Method Pattern
# ============================================================================

class NotificationChannel(ABC):
    """Abstract interface for all notification delivery channels and decorators."""

    @property
    @abstractmethod
    def channel_name(self) -> str:
        pass

    @abstractmethod
    def send(self, recipient: str, title: str, body: str) -> DeliveryStatus:
        """Sends notification to recipient."""
        pass


class BaseNotificationChannel(NotificationChannel):
    """
    Template Method Pattern implementation enforcing standard delivery workflow:
    compile_payload() -> validate_recipient() -> execute_send() -> log_metrics()
    """

    def send(self, recipient: str, title: str, body: str) -> DeliveryStatus:
        if not self._validate_recipient(recipient):
            return DeliveryStatus(
                is_success=False,
                channel_name=self.channel_name,
                message_id="",
                error_reason=f"Invalid recipient format for channel {self.channel_name}"
            )

        payload = self._compile_payload(title, body)
        return self._execute_send(recipient, payload)

    def _validate_recipient(self, recipient: str) -> bool:
        return len(recipient.strip()) > 0

    def _compile_payload(self, title: str, body: str) -> MessagePayload:
        return MessagePayload(recipient="", title=title.strip(), body=body.strip())

    @abstractmethod
    def _execute_send(self, recipient: str, payload: MessagePayload) -> DeliveryStatus:
        pass


# ============================================================================
# 3. Concrete Channels
# ============================================================================

class EmailChannel(BaseNotificationChannel):
    def __init__(self, smtp_host: str, force_failure: bool = False):
        self._smtp_host = smtp_host
        self.force_failure = force_failure

    @property
    def channel_name(self) -> str:
        return "Email"

    def _validate_recipient(self, recipient: str) -> bool:
        return "@" in recipient

    def _execute_send(self, recipient: str, payload: MessagePayload) -> DeliveryStatus:
        if self.force_failure:
            raise TransientDeliveryException("SMTP connection timed out (504).")

        logger.info(f"[EMAIL -> {recipient}] Subject: '{payload.title}' | Body: '{payload.body}'")
        return DeliveryStatus(
            is_success=True,
            channel_name=self.channel_name,
            message_id=f"msg_email_{int(time.time()*1000)}"
        )


class SMSChannel(BaseNotificationChannel):
    def __init__(self, provider_key: str):
        self._provider_key = provider_key

    @property
    def channel_name(self) -> str:
        return "SMS"

    def _validate_recipient(self, recipient: str) -> bool:
        # Accepts digits, +, or valid phone identifier
        return len(recipient) > 0 and (recipient.startswith("+") or any(char.isdigit() for char in recipient))

    def _execute_send(self, recipient: str, payload: MessagePayload) -> DeliveryStatus:
        logger.info(f"[SMS -> {recipient}] SMS: {payload.body}")
        return DeliveryStatus(
            is_success=True,
            channel_name=self.channel_name,
            message_id=f"msg_sms_{int(time.time()*1000)}"
        )


# ============================================================================
# 4. OOP Decorators (Decorator Pattern for Cross-Cutting Concerns)
# ============================================================================

class ChannelDecorator(NotificationChannel):
    """Base OOP Decorator wrapping a NotificationChannel."""

    def __init__(self, wrapped: NotificationChannel):
        self._wrapped = wrapped

    @property
    def channel_name(self) -> str:
        return self._wrapped.channel_name

    def send(self, recipient: str, title: str, body: str) -> DeliveryStatus:
        return self._wrapped.send(recipient, title, body)


class AuditLogDecorator(ChannelDecorator):
    """Decorator adding pre- and post-dispatch audit logging."""

    def send(self, recipient: str, title: str, body: str) -> DeliveryStatus:
        start_time = time.monotonic()
        logger.info(f"AUDIT LOG [START]: Dispatching via {self.channel_name} to {recipient}")
        
        status = super().send(recipient, title, body)
        
        elapsed_ms = (time.monotonic() - start_time) * 1000
        logger.info(
            f"AUDIT LOG [END]: {self.channel_name} status={status.is_success} "
            f"latency={elapsed_ms:.2f}ms"
        )
        return status


class RetryDecorator(ChannelDecorator):
    """Decorator adding exponential/linear retries on transient delivery failures."""

    def __init__(self, wrapped: NotificationChannel, max_retries: int = 3, delay_sec: float = 0.1):
        super().__init__(wrapped)
        self._max_retries = max_retries
        self._delay_sec = delay_sec

    def send(self, recipient: str, title: str, body: str) -> DeliveryStatus:
        attempts = 0
        last_error = ""

        for attempt in range(1, self._max_retries + 1):
            attempts = attempt
            try:
                status = super().send(recipient, title, body)
                if status.is_success:
                    return DeliveryStatus(
                        is_success=True,
                        channel_name=status.channel_name,
                        message_id=status.message_id,
                        attempts=attempts
                    )
            except TransientDeliveryException as e:
                last_error = str(e)
                logger.warning(f"RetryDecorator: Attempt {attempt}/{self._max_retries} failed for {self.channel_name}: {e}")
                time.sleep(self._delay_sec * attempt)

        return DeliveryStatus(
            is_success=False,
            channel_name=self.channel_name,
            message_id="",
            attempts=attempts,
            error_reason=f"Exhausted {self._max_retries} retries. Last error: {last_error}"
        )


# ============================================================================
# 5. Observer Pattern (Notification Dispatcher / Event Manager)
# ============================================================================

class NotificationDispatcher:
    """
    Publisher in Observer Pattern. Maintains event subscriptions and dispatches
    events to registered channel observers.
    """

    def __init__(self):
        self._subscribers: Dict[str, List[NotificationChannel]] = {}

    def subscribe(self, event_type: str, channel: NotificationChannel) -> None:
        """Subscribes a channel to an event topic."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        if channel not in self._subscribers[event_type]:
            self._subscribers[event_type].append(channel)
            logger.info(f"Subscribed channel {channel.channel_name} to topic: {event_type}")

    def unsubscribe(self, event_type: str, channel: NotificationChannel) -> None:
        """Unsubscribes a channel from an event topic."""
        if event_type in self._subscribers:
            self._subscribers[event_type] = [c for c in self._subscribers[event_type] if c != channel]

    def dispatch(self, event: NotificationEvent) -> List[DeliveryStatus]:
        """Notifies all subscribed channels of an incoming event."""
        channels = self._subscribers.get(event.event_type, [])
        if not channels:
            logger.warning(f"No channels subscribed to event topic: {event.event_type}")
            return []

        results = []
        title = f"Alert: {event.event_type}"
        body = f"Event ID {event.event_id} details: {event.payload_data}"

        for channel in channels:
            status = channel.send(recipient=event.recipient_id, title=title, body=body)
            results.append(status)
        return results


# ============================================================================
# 6. Verification Test Suite Execution
# ============================================================================

def run_test_suite():
    print("🚀 Starting Pluggable Notification Engine LLD Test Suite...\n")

    dispatcher = NotificationDispatcher()

    # Create channels wrapped with Decorators
    raw_email = EmailChannel(smtp_host="smtp.sendgrid.com")
    resilient_email = RetryDecorator(AuditLogDecorator(raw_email), max_retries=3)

    raw_sms = SMSChannel(provider_key="tw_123")
    resilient_sms = AuditLogDecorator(raw_sms)

    dispatcher.subscribe("ORDER_PLACED", resilient_email)
    dispatcher.subscribe("ORDER_PLACED", resilient_sms)

    # Test 1: Multi-Channel Dispatch (Observer Pattern)
    print("🧪 Test 1: Multi-Channel Event Dispatch (Observer)...")
    event1 = NotificationEvent(
        event_id="evt_101",
        event_type="ORDER_PLACED",
        recipient_id="+15550199_alice@example.com",
        payload_data={"order_id": "ord_99", "amount": 199.99}
    )
    statuses1 = dispatcher.dispatch(event1)
    assert len(statuses1) == 2
    assert all(s.is_success for s in statuses1)
    print("  ✅ Successfully dispatched event to 2 subscribed channels.")

    # Test 2: Retry Decorator on Transient Failure
    print("\n🧪 Test 2: Retry Decorator Handling Failure...")
    failing_email = EmailChannel(smtp_host="smtp.failing.com", force_failure=True)
    retry_failing_email = RetryDecorator(failing_email, max_retries=2, delay_sec=0.01)

    fail_status = retry_failing_email.send("bob@example.com", "Test", "Content")
    assert fail_status.is_success == False
    assert fail_status.attempts == 2
    print("  ✅ RetryDecorator correctly retried 2 times before returning failure status.")

    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_test_suite()
