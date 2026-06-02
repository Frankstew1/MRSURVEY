"""Chaos testing suite for SurveyBot Enterprise resilience.

These tests simulate catastrophic failures in the distributed architecture
to ensure the OrchestrationCoordinator, RuntimeFSM, and BrowserManager recover gracefully.
"""

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock
from surveybot.core.coordinator import OrchestrationCoordinator
from surveybot.core.events import EventBus, ErrorOccurred
from surveybot.core.session import SessionManager, RuntimeController
from surveybot.core.browser import BrowserManager
from surveybot.core.fsm import RuntimeFSM, RuntimeState, IllegalStateTransitionError

@pytest.mark.asyncio
async def test_redis_connection_drop_recovery():
    """Simulates a Redis connection drop and verifies the coordinator handles it."""
    event_bus = EventBus()
    session_manager = MagicMock(spec=SessionManager)
    runtime_controller = MagicMock(spec=RuntimeController)
    
    coordinator = OrchestrationCoordinator(event_bus, session_manager, runtime_controller)
    
    # Simulate a Redis lock acquisition failure due to connection drop
    coordinator._redis.lock = MagicMock(side_effect=ConnectionError("Redis connection lost"))
    
    event = ErrorOccurred(session_id="test_session_123", exception_type="test", error_message="test")
    
    payload = {
        "event_id": event.event_id,
        "event_type": event.event_name,
        "data": {k: str(v) for k, v in event.__dict__.items() if not k.startswith("_")}
    }
    try:
        await coordinator.handle_stream_message("12345-0", payload)
        # Event loop needs a tiny tick for the create_task to execute
        await asyncio.sleep(0.05)
    except Exception as e:
        pytest.fail(f"Coordinator crashed on Redis disconnect: {e}")

@pytest.mark.asyncio
async def test_browser_crash_circuit_breaker():
    """Simulates repeated browser crashes to trigger the circuit breaker."""
    browser_manager = BrowserManager(max_instances=1)
    
    # Mock playwright launch to fail repeatedly
    browser_manager._playwright = MagicMock()
    browser_manager._playwright.chromium.launch = AsyncMock(side_effect=RuntimeError("Browser crashed on startup"))
    
    # Force the circuit breaker to trip
    failures = 0
    for _ in range(5):
        try:
            await browser_manager.acquire_browser()
        except Exception:
            failures += 1
            
    assert failures == 5
    
    from surveybot.core.circuit_breaker import CircuitBreakerError
    # The 6th attempt should hit the CircuitBreakerError immediately without trying to launch
    with pytest.raises(CircuitBreakerError):
        await browser_manager.acquire_browser()

@pytest.mark.asyncio
async def test_state_machine_corruption():
    """Simulates an invalid state transition and verifies strict FSM validation catches it."""
    fsm = RuntimeFSM(session_id="test_session_456")
    
    assert fsm.state == RuntimeState.INITIALIZING
    
    # Attempt illegal transition
    with pytest.raises(IllegalStateTransitionError):
        await fsm.transition_to(RuntimeState.COMPLETED)
        
    assert fsm.state == RuntimeState.INITIALIZING
