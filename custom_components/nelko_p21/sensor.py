"""Sensors."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import NelkoConfigEntry, NelkoCoordinator
from .entity import NelkoEntity
from .protocol import PrinterState, Status

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class NelkoSensorDescription(SensorEntityDescription):
    """Describe how a sensor reads the printer state."""

    value: Callable[[PrinterState], str | int | None]
    attributes: Callable[[PrinterState], Mapping[str, Any]] | None = None


def _label_size(state: PrinterState) -> str | None:
    label = state.roll.label
    return f"{label.width_mm} × {label.length_mm} mm" if label else None


SENSORS = (
    NelkoSensorDescription(
        key="battery",
        device_class=SensorDeviceClass.BATTERY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda state: state.battery.percent,
    ),
    NelkoSensorDescription(
        key="status",
        device_class=SensorDeviceClass.ENUM,
        options=[status.name.lower() for status in Status],
        value=lambda state: state.roll.status.name.lower(),
    ),
    NelkoSensorDescription(
        key="label",
        value=_label_size,
        attributes=lambda state: {
            "color": state.roll.color,
            "paper_type": state.roll.paper_type,
            "paper_code": state.roll.paper_code,
        },
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NelkoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors."""
    async_add_entities(NelkoSensor(entry.runtime_data, item) for item in SENSORS)


class NelkoSensor(NelkoEntity, SensorEntity):
    """A value read from the printer."""

    entity_description: NelkoSensorDescription

    def __init__(self, coordinator: NelkoCoordinator, description: NelkoSensorDescription) -> None:
        """Set the description."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> str | int | None:
        """Return the value."""
        data = self.coordinator.data
        return self.entity_description.value(data) if data else None

    @property
    def extra_state_attributes(self) -> Mapping[str, Any] | None:
        """Return details."""
        data = self.coordinator.data
        attributes = self.entity_description.attributes
        return attributes(data) if data and attributes else None
