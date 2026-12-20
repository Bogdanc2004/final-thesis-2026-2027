from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable

logger = logging.getLogger(__name__)


class WaterPump:
    """Fail-safe GPIO relay controller for the irrigation water pump."""

    def __init__(self, pin: int, active_high: bool = False) -> None:
        from gpiozero import OutputDevice

        self._relay = OutputDevice(pin, active_high=active_high, initial_value=False)

    @property
    def is_active(self) -> bool:
        return bool(self._relay.is_active)

    def turn_on(self) -> None:
        self._relay.on()
        logger.info("Water pump turned ON.")

    def turn_off(self) -> None:
        self._relay.off()
        logger.info("Water pump turned OFF.")

    def close(self) -> None:
        self._relay.close()

    def run_cycle(
        self,
        duration_sec: float,
        stop_event: threading.Event | None = None,
        on_start: Callable[[], None] | None = None,
        on_stop: Callable[[], None] | None = None,
    ) -> None:
        """Run the pump for duration_sec and guarantee it is turned off afterward."""
        try:
            self.turn_on()
            if on_start is not None:
                on_start()

            if stop_event is not None:
                stop_event.wait(duration_sec)
            else:
                time.sleep(duration_sec)
        finally:
            self.turn_off()
            if on_stop is not None:
                on_stop()

