from __future__ import annotations

from typing import Protocol

from sensors import SensorReading


class DecisionEngine(Protocol):
    """Interface for irrigation decision strategies (threshold rule or ML model)."""

    def should_water(self, reading: SensorReading) -> bool:
        """Return True if the pump should run for the given sensor reading."""
        ...


class ThresholdDecisionEngine:
    """Temporary local rule-based decision engine used while the ML model is updated.

    When the updated ML model is ready, implement a new class conforming to the
    ``DecisionEngine`` protocol (for example ``ModelDecisionEngine``) and pass it
    into ``run_iteration`` from ``main.py`` without changing sensor, actuator, or
    telemetry code.
    """

    def __init__(self, soil_moisture_threshold: float) -> None:
        self.soil_moisture_threshold = soil_moisture_threshold

    def should_water(self, reading: SensorReading) -> bool:
        return reading.soil_humidity < self.soil_moisture_threshold

