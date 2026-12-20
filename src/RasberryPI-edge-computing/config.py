from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent


def _get_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be an integer, got {raw!r}") from exc


def _get_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be a number, got {raw!r}") from exc


def _get_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"Environment variable {name} must be a boolean, got {raw!r}")


@dataclass(frozen=True)
class Config:
    device_name: str = "Planterra"
    aws_endpoint: str = ""
    aws_port: int = 8883
    ca_path: str = ""
    cert_path: str = ""
    key_path: str = ""
    mqtt_topic: str = "test/topic"

    relay_pin: int = 17
    relay_active_high: bool = False
    i2c_bus: int = 1
    soil_adc_channel: int = 1
    soil_dry_raw: int = 17080
    soil_wet_raw: int = 10500

    dht_temp_path: str = "/sys/bus/iio/devices/iio:device0/in_temp_input"
    dht_hum_path: str = "/sys/bus/iio/devices/iio:device0/in_humidityrelative_input"
    dht_max_retries: int = 3
    dht_retry_delay_sec: float = 2.0

    soil_moisture_threshold: float = 30.0
    pump_duration_sec: float = 5.0
    loop_interval_sec: float = 3600.0
    failed_read_retry_sec: float = 60.0
    log_level: str = "INFO"

    @property
    def aws_configured(self) -> bool:
        return all([self.aws_endpoint, self.ca_path, self.cert_path, self.key_path])

    @classmethod
    def from_env(cls, env_path: Path | None = None) -> Config:
        load_dotenv(env_path or BASE_DIR / ".env")
        return cls(
            device_name=os.getenv("DEVICE_NAME", cls.device_name),
            aws_endpoint=os.getenv("AWS_ENDPOINT", cls.aws_endpoint).strip(),
            aws_port=_get_int("AWS_PORT", cls.aws_port),
            ca_path=os.getenv("CA_PATH", cls.ca_path).strip(),
            cert_path=os.getenv("CERT_PATH", cls.cert_path).strip(),
            key_path=os.getenv("KEY_PATH", cls.key_path).strip(),
            mqtt_topic=os.getenv("MQTT_TOPIC", cls.mqtt_topic),
            relay_pin=_get_int("RELAY_PIN", cls.relay_pin),
            relay_active_high=_get_bool("RELAY_ACTIVE_HIGH", cls.relay_active_high),
            i2c_bus=_get_int("I2C_BUS", cls.i2c_bus),
            soil_adc_channel=_get_int("SOIL_ADC_CHANNEL", cls.soil_adc_channel),
            soil_dry_raw=_get_int("SOIL_DRY_RAW", cls.soil_dry_raw),
            soil_wet_raw=_get_int("SOIL_WET_RAW", cls.soil_wet_raw),
            dht_temp_path=os.getenv("DHT_TEMP_PATH", cls.dht_temp_path),
            dht_hum_path=os.getenv("DHT_HUM_PATH", cls.dht_hum_path),
            dht_max_retries=_get_int("DHT_MAX_RETRIES", cls.dht_max_retries),
            dht_retry_delay_sec=_get_float("DHT_RETRY_DELAY_SEC", cls.dht_retry_delay_sec),
            soil_moisture_threshold=_get_float(
                "SOIL_MOISTURE_THRESHOLD", cls.soil_moisture_threshold
            ),
            pump_duration_sec=_get_float("PUMP_DURATION_SEC", cls.pump_duration_sec),
            loop_interval_sec=_get_float("LOOP_INTERVAL_SEC", cls.loop_interval_sec),
            failed_read_retry_sec=_get_float("FAILED_READ_RETRY_SEC", cls.failed_read_retry_sec),
            log_level=os.getenv("LOG_LEVEL", cls.log_level).upper(),
        )

