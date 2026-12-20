from __future__ import annotations

import datetime
import logging
import time
from dataclasses import dataclass

import adafruit_ads1x15.ads1115 as ADS
from adafruit_ads1x15.analog_in import AnalogIn
from adafruit_extended_bus import ExtendedI2C as I2C


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SensorReading:
    temperature: float
    air_humidity: float
    soil_humidity: float
    soil_raw: int
    timestamp: str


def humidity_map(read_value: int, max_value: int, min_value: int) -> float:
    """Map a raw capacitive ADC reading to a clamped soil moisture percentage [0.0, 100.0]."""
    if max_value == min_value:
        raise ValueError("max_value and min_value must differ for humidity mapping")

    percent = (max_value - read_value) * 100 / (max_value - min_value)
    if percent > 100.0:
        return 100.0
    if percent < 0.0:
        return 0.0
    return round(percent, 1)


class DHT11Sensor:
    """Reads ambient temperature and relative humidity from Linux IIO sysfs files."""

    def __init__(
        self,
        temp_path: str,
        hum_path: str,
        max_retries: int = 3,
        retry_delay_sec: float = 2.0,
    ) -> None:
        self.temp_path = temp_path
        self.hum_path = hum_path
        self.max_retries = max(1, max_retries)
        self.retry_delay_sec = retry_delay_sec

    def read(self) -> tuple[float | None, float | None]:
        for attempt in range(1, self.max_retries + 1):
            try:
                # Re-open sysfs virtual files on every read so the kernel refreshes values.
                with open(self.temp_path, "r", encoding="utf-8") as f:
                    raw_temperature = int(f.read().strip())
                with open(self.hum_path, "r", encoding="utf-8") as f:
                    raw_humidity = int(f.read().strip())

                return raw_temperature / 1000.0, raw_humidity / 1000.0
            except (OSError, ValueError) as exc:
                logger.warning(
                    "DHT11 read failed (attempt %d/%d): %s",
                    attempt,
                    self.max_retries,
                    exc,
                )
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay_sec)

        return None, None


class SoilMoistureSensor:
    """Reads a capacitive soil moisture sensor via an ADS1115 ADC over I2C."""

    def __init__(self, i2c_bus: int, channel: int, dry_raw: int, wet_raw: int) -> None:
        import adafruit_ads1x15.ads1115 as ADS
        from adafruit_ads1x15.analog_in import AnalogIn
        from adafruit_extended_bus import ExtendedI2C as I2C

        self.dry_raw = dry_raw
        self.wet_raw = wet_raw
        self._i2c = I2C(i2c_bus)
        self._ads = ADS.ADS1115(self._i2c)
        self._channel = AnalogIn(self._ads, channel)

    def read_raw(self) -> int:
        return int(self._channel.value)

    def read_percent(self) -> tuple[float, int]:
        raw_value = self.read_raw()
        percent = humidity_map(raw_value, self.dry_raw, self.wet_raw)
        return percent, raw_value


class SensorSuite:
    """Aggregates all edge sensors into a single SensorReading."""

    def __init__(self, dht: DHT11Sensor, soil: SoilMoistureSensor) -> None:
        self.dht = dht
        self.soil = soil

    def read(self) -> SensorReading | None:
        soil_hum, soil_raw = self.soil.read_percent()
        temp, air_hum = self.dht.read()
        if temp is None or air_hum is None:
            return None

        return SensorReading(
            temperature=temp,
            air_humidity=air_hum,
            soil_humidity=soil_hum,
            soil_raw=soil_raw,
            timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        )
