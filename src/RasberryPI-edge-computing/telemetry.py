from __future__ import annotations

import datetime
import json
import logging
import ssl
from typing import Any

from config import Config
from sensors import SensorReading

logger = logging.getLogger(__name__)


class AwsIotTelemetry:
    """Non-blocking AWS IoT Core MQTT publisher that degrades gracefully when offline."""

    def __init__(self, config: Config) -> None:
        self.config = config
        self._client: Any = None
        self._connected = False
        self._loop_started = False

    def _on_connect(self, client: Any, userdata: Any, flags: Any, rc: int) -> None:
        if rc == 0:
            self._connected = True
            logger.info(
                "Connected to AWS IoT Core at %s:%d.",
                self.config.aws_endpoint,
                self.config.aws_port,
            )
        else:
            self._connected = False
            logger.warning("AWS IoT Core connection failed with result code %s.", rc)

    def _on_disconnect(self, client: Any, userdata: Any, rc: int) -> None:
        self._connected = False
        if rc != 0:
            logger.warning(
                "Unexpected disconnect from AWS IoT Core (rc=%s). Will retry in background.",
                rc,
            )
        else:
            logger.info("Disconnected from AWS IoT Core.")

    def connect(self) -> None:
        """Start asynchronous MQTT connection if AWS IoT settings are configured."""
        if not self.config.aws_configured:
            logger.warning(
                "AWS IoT Core is not fully configured; running in local-only offline mode."
            )
            return

        try:
            import paho.mqtt.client as mqtt

            client = mqtt.Client()
            client.tls_set(
                ca_certs=self.config.ca_path,
                certfile=self.config.cert_path,
                keyfile=self.config.key_path,
                cert_reqs=ssl.CERT_REQUIRED,
                tls_version=ssl.PROTOCOL_TLS_CLIENT,
                ciphers=None,
            )
            client.on_connect = self._on_connect
            client.on_disconnect = self._on_disconnect
            client.reconnect_delay_set(min_delay=5, max_delay=120)
            client.connect_async(
                self.config.aws_endpoint,
                self.config.aws_port,
                keepalive=60,
            )
            client.loop_start()
            self._client = client
            self._loop_started = True
            logger.info("AWS IoT Core background connection initiated.")
        except Exception as exc:
            logger.error(
                "Failed to initialize AWS IoT Core MQTT client: %s. Continuing in offline mode.",
                exc,
            )
            self._client = None
            self._loop_started = False
            self._connected = False

    def _publish(self, payload: dict[str, Any]) -> bool:
        if self._client is None:
            return False

        try:
            message = json.dumps(payload)
            info = self._client.publish(self.config.mqtt_topic, message, qos=1)
            if info.rc != 0:
                logger.warning("MQTT publish queued/failed with rc=%s.", info.rc)
                return False
            return True
        except Exception as exc:
            logger.warning("MQTT publish error: %s", exc)
            return False

    def publish_sensors(self, reading: SensorReading) -> bool:
        payload = {
            "Device": self.config.device_name,
            "Temperature": reading.temperature,
            "Air_Humidity": reading.air_humidity,
            "Soil_Humidity": reading.soil_humidity,
            "Timestamp": reading.timestamp,
        }
        return self._publish(payload)

    def publish_relay_state(self, state: str) -> bool:
        payload = {
            "Device": self.config.device_name,
            "Relay": state,
            "Timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        return self._publish(payload)

    def disconnect(self) -> None:
        if self._client is None:
            return
        try:
            if self._loop_started:
                self._client.loop_stop()
            self._client.disconnect()
        except Exception as exc:
            logger.warning("Error while disconnecting MQTT client: %s", exc)
        finally:
            self._connected = False
            self._loop_started = False
            self._client = None
