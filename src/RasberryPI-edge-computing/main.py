from __future__ import annotations

import logging
import signal
import sys
import threading
from types import FrameType

from actuator import WaterPump
from config import Config
from decision import DecisionEngine, ThresholdDecisionEngine
from sensors import DHT11Sensor, SensorSuite, SoilMoistureSensor
from telemetry import AwsIotTelemetry

logger = logging.getLogger(__name__)


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
        stream=sys.stdout,
    )


def run_iteration(
    sensors: SensorSuite,
    pump: WaterPump,
    decision_engine: DecisionEngine,
    telemetry: AwsIotTelemetry,
    config: Config,
    stop_event: threading.Event,
) -> bool:
    """Execute one sensing, telemetry, decision, and actuation cycle.

    Returns True when a valid sensor reading was processed, or False when
    readings could not be obtained (so the caller can retry sooner).
    """
    reading = sensors.read()
    if reading is None:
        logger.warning("Waiting for valid DHT11 sensor data; retrying soon.")
        return False

    logger.info(
        "Reading: temp=%.1fC, air_hum=%.1f%%, soil_hum=%.1f%% (raw=%d)",
        reading.temperature,
        reading.air_humidity,
        reading.soil_humidity,
        reading.soil_raw,
    )
    telemetry.publish_sensors(reading)

    if decision_engine.should_water(reading):
        logger.info(
            "Soil moisture %.1f%% is below threshold %.1f%%; pumping for %.1fs.",
            reading.soil_humidity,
            config.soil_moisture_threshold,
            config.pump_duration_sec,
        )
        pump.run_cycle(
            config.pump_duration_sec,
            stop_event=stop_event,
            on_start=lambda: telemetry.publish_relay_state("on"),
            on_stop=lambda: telemetry.publish_relay_state("off"),
        )
    else:
        logger.info("Soil moisture %.1f%% is sufficient; pump remains OFF.", reading.soil_humidity)
        if pump.is_active:
            pump.turn_off()
            telemetry.publish_relay_state("off")

    return True


def main() -> None:
    config = Config.from_env()
    setup_logging(config.log_level)

    stop_event = threading.Event()

    def _handle_stop(signum: int, _frame: FrameType | None) -> None:
        logger.info("Received signal %s; shutting down cleanly...", signum)
        stop_event.set()

    signal.signal(signal.SIGINT, _handle_stop)
    signal.signal(signal.SIGTERM, _handle_stop)

    try:
        dht = DHT11Sensor(
            temp_path=config.dht_temp_path,
            hum_path=config.dht_hum_path,
            max_retries=config.dht_max_retries,
            retry_delay_sec=config.dht_retry_delay_sec,
        )
        soil = SoilMoistureSensor(
            i2c_bus=config.i2c_bus,
            channel=config.soil_adc_channel,
            dry_raw=config.soil_dry_raw,
            wet_raw=config.soil_wet_raw,
        )
        sensors = SensorSuite(dht=dht, soil=soil)
        pump = WaterPump(pin=config.relay_pin, active_high=config.relay_active_high)
    except Exception as exc:
        logger.critical("Critical startup error initializing hardware: %s", exc)
        sys.exit(1)

    decision_engine = ThresholdDecisionEngine(
        soil_moisture_threshold=config.soil_moisture_threshold
    )
    telemetry = AwsIotTelemetry(config)
    telemetry.connect()

    logger.info("Planterra edge service started (threshold=%.1f%%).", config.soil_moisture_threshold)
    try:
        while not stop_event.is_set():
            try:
                ok = run_iteration(
                    sensors=sensors,
                    pump=pump,
                    decision_engine=decision_engine,
                    telemetry=telemetry,
                    config=config,
                    stop_event=stop_event,
                )
                wait_sec = config.loop_interval_sec if ok else config.failed_read_retry_sec
            except Exception as exc:
                logger.exception("Cycle error: %s. Turning off pump for safety.", exc)
                if pump.is_active:
                    pump.turn_off()
                    telemetry.publish_relay_state("off")
                wait_sec = config.failed_read_retry_sec

            stop_event.wait(wait_sec)
    finally:
        logger.info("Stopping pump and disconnecting telemetry...")
        pump.turn_off()
        pump.close()
        telemetry.disconnect()
        logger.info("Planterra edge service stopped.")


if __name__ == "__main__":
    main()