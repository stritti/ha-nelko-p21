"""Constants for the Nelko P21 integration."""

from typing import Final

DOMAIN: Final = "nelko_p21"

CONF_CONNECTION: Final = "connection"
CONF_LABEL_LENGTH: Final = "label_length"
CONF_LABEL_WIDTH: Final = "label_width"
CONF_POLL_MINUTES: Final = "poll_minutes"

CONNECTION_AUTO: Final = "auto"
CONNECTION_BLE: Final = "ble"
CONNECTION_CLASSIC: Final = "classic"
CONNECTIONS: Final = [CONNECTION_AUTO, CONNECTION_BLE, CONNECTION_CLASSIC]

# Limits in millimetres. services.yaml repeats them, tests keep both in step.
LABEL_WIDTH_RANGE: Final = (6, 16)
LABEL_LENGTH_RANGE: Final = (10, 150)
